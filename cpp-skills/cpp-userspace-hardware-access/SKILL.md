---
name: cpp-userspace-hardware-access
description: Use when accessing Linux device interfaces from C++ userspace. Covers ioctl contracts and type safety, sysfs and configfs, GPIO and I2C and SPI character devices, UIO and mmap of device memory, udev integration. Not for kernel driver implementation (in-kernel work is out of scope for this area), microcontroller peripheral wrappers (see cpp-hardware-abstraction), RAII descriptor wrapping (see cpp-posix-resource-wrappers).
---

# Userspace Hardware Access

## Scope
In: reading and honoring ioctl contracts, sysfs and configfs access, GPIO/I2C/SPI character-device interfaces, UIO and mmap of device memory, udev event handling, device-node permission model.
Out (see other skills): kernel driver implementation → out of scope for this area; microcontroller register and HAL wrappers → cpp-hardware-abstraction; RAII descriptor wrapper design → cpp-posix-resource-wrappers; kernel ABI stability across versions → cpp-kernel-interface-boundaries; errno-to-error-contract taxonomy → cpp-error-handling; image and recipe integration → cpp-embedded-linux-integration.

## Workflow
1. **Identify the interface the kernel already exposes**, preferring in order: sysfs attribute → dedicated character device → UIO → anything that would require kernel code (out of scope for this area). Do not reinvent an access path a mainline driver already provides.
2. **Read the ioctl contract from the kernel header or driver source**, never from a blog: decode each request number into direction, argument size, magic letter, and sequence with the `_IO` family. The argument struct layout and padding are part of the ABI → cpp-kernel-interface-boundaries.
3. **Define ioctl numbers in C++ with the same `_IOR`/`_IOW` macros and struct** as the driver; never hardcode the numeric constant — a size or type mismatch silently corrupts the argument instead of failing.
4. **Wrap the call**: `ioctl` returns -1 with `errno` set on failure (some legacy drivers return other values — check the driver); map errno to the project error contract → cpp-error-handling; retry only on `EINTR`; `ENOTTY` means the driver does not implement that number.
5. **Split sysfs from char devices** by the table below: sysfs for single text values, char device for binary structs, transactions, or `poll()`. Treat every sysfs write as whole-file replacement and never assume atomicity across two attributes.
6. **Use the current userspace API per bus**: libgpiod against `/dev/gpiochipN` for GPIO (the `/sys/class/gpio` sysfs API and `/dev/gpioN` are deprecated — never new code), `I2C_RDWR`/`I2C_SMBUS` on `/dev/i2c-N`, `SPI_IOC_MESSAGE` on `/dev/spidevB.C`.
7. **Map device memory through UIO** when a driver exposes registers plus an interrupt fd; use `/dev/mem` only for bring-up, never in shipped code. mmap offsets must be page-aligned (`sysconf(_SC_PAGESIZE)`) and every access stays inside the mapped length.
8. **React to device events through a udev monitor**, matching on stable properties (`idVendor`/`idProduct`, `DEVTYPE`), never on `/dev` names that can swap order between boots; ship a `SYMLINK=` rule for a stable path.
9. **Verify**: on a machine without the hardware every open fails into the project error contract with no crash or hang; ioctls are exercised against a mock driver (e.g. `uio_pdrv_genirq`); shipped rules pass `udevadm test` and `udevadm monitor` shows the expected events.

## Ioctl contracts
| Macro | Data flow | Kernel writes back? | Typical use |
|---|---|---|---|
| `_IO(magic, seq)` | no payload | no | trigger, reset |
| `_IOR(magic, seq, T)` | kernel fills struct `T` | yes | read status/register block |
| `_IOW(magic, seq, T)` | kernel reads struct `T` | no | configure |
| `_IOWR(magic, seq, T)` | both directions | yes | read-modify-write block |

```c
#include <sys/ioctl.h>
/* contract copied verbatim from the driver header; magic 'K', seq 1 */
struct sensors_ioc_read { uint32_t channel; uint32_t flags; int32_t value; };
#define SENSORS_IOC_READ  _IOWR('K', 1, struct sensors_ioc_read)
#define SENSORS_IOC_RESET _IO('K', 2)

sensors_ioc_read req{.channel = ch};
if (ioctl(fd, SENSORS_IOC_READ, &req) == -1)  /* ENOTTY: wrong driver/node */
    return map_errno(errno);                  /* errno → cpp-error-handling */
```

## Interface selection
| Interface | Use when | Pitfall |
|---|---|---|
| sysfs `/sys/.../attr` | one text value, config or status | parse with `strtol` and check errno; values can change between read and write |
| configfs | admin creates/deletes kernel objects | directory-tree API, write order matters, never a hot path |
| char device + ioctl | binary structs, transactions, `poll()` | contract lives in driver source → cpp-kernel-interface-boundaries |
| libgpiod `/dev/gpiochipN` | GPIO lines as handles with events | old `/sys/class/gpio` and `/dev/gpioN` are deprecated — never new code |
| `/dev/i2c-N` + `I2C_RDWR` | multi-message I2C transactions | one fd per bus segment; NACK surfaces as `ENXIO` |
| `/dev/spidevB.C` + `SPI_IOC_MESSAGE` | SPI transfers | mode/word-length/speed are per-fd state; concurrent users need arbitration |
| UIO `/dev/uioN` | driver hands you mmap'd registers + interrupt fd | mmap offset page-aligned; read the fd to ack the IRQ |
| `/dev/mem` | bring-up only | never shipped: no isolation, often locked by STRICT_DEVMEM |

## Device discovery and events (udev)
```c
struct udev *udev = udev_new();
struct udev_monitor *mon = udev_monitor_new_from_netlink(udev, "udev");
udev_monitor_filter_add_match_subsystem_devtype(mon, "usbmisc", nullptr);
udev_monitor_enable_receiving(mon);
int fd = udev_monitor_get_fd(mon);      /* add to the poll loop, never sleep-loop */
/* on readable: */
struct udev_device *dev = udev_monitor_receive_device(mon);
const char *action = udev_device_get_action(dev);   /* "add" / "remove" / "change" */
```
Ship a rule so the application opens a stable name instead of a race-prone device path:
```udev
# 90-myboard.rules — udevadm test /sys/.../ttyUSB0 must print the symlink
KERNEL=="ttyUSB*", ATTRS{idVendor}=="1a86", ATTRS{idProduct}=="7523", \
  SYMLINK+="myboard", MODE="0660", GROUP="plugdev"
```

## Rules
- Never hardcode an ioctl number; build it with the same `_IO`/`_IOR`/`_IOW`/`_IOWR` macros and argument struct the driver uses, and cite the header in a comment.
- Never use the deprecated GPIO sysfs API or `/dev/gpioN`; use libgpiod against `/dev/gpiochipN`.
- Never ship `/dev/mem` mappings in production code; go through UIO or a proper driver interface → cpp-kernel-interface-boundaries.
- Never match devices on `/dev` names; match on stable udev properties and open the `SYMLINK=` path instead.
- Prefer polling a udev monitor fd over polling for device-node existence.
- Treat every sysfs read as fallible and every write as whole-file replacement; never assume atomicity across two attributes.
- mmap device memory only at page-aligned offsets and never access beyond the mapped length → cpp-posix-resource-wrappers.
- Never block indefinitely on a device fd in a main loop; arm `poll()` with an explicit timeout and handle `POLLERR`.

## Done when
- Every ioctl number in the code is built with `_IO`/`_IOR`/`_IOW`/`_IOWR` from a struct copied from the kernel or driver header, with the contract source cited in a comment.
- On a machine without the hardware, every device open fails into the project error contract (ENOENT/EACCES/ENOTTY covered) with no crash or hang, proven by a test → cpp-integration-testing.
- GPIO, I2C, and SPI access go through libgpiod, `I2C_RDWR`, and `SPI_IOC_MESSAGE` respectively, and a grep finds no `/sys/class/gpio` or `/dev/gpio` usage in new code.
- Device presence is handled by a udev monitor, and every shipped udev rule passes `udevadm test` and yields its `SYMLINK=` name.
- Any device-memory mmap goes through UIO, is page-aligned, and is exercised against a mock UIO driver such as `uio_pdrv_genirq`.
