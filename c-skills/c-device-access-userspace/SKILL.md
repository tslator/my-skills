---
name: c-device-access-userspace
description: Use when reaching hardware from Linux userspace. Covers character devices under /dev, sysfs and configfs, ioctl contracts, GPIO and I2C and SPI userspace APIs, UIO and VFIO, mmap of device memory, permissions and udev rules. Not for writing the kernel driver (see c-kernel-char-devices), embedded bare-metal drivers (see c-peripheral-drivers), tracing tools (see c-performance-tracing).
---

# Device Access from Userspace

## Scope
In: `/dev` character devices, sysfs/configfs conventions, ioctl contracts, the GPIO/I2C/SPI
userspace APIs, UIO and VFIO, mapping device memory, permissions and udev rules.
Out (see other skills): implementing the driver itself → c-kernel-char-devices, bare-metal
register drivers → c-peripheral-drivers, perf/bpf observation → c-performance-tracing,
generic ioctl plumbing → c-posix-and-syscalls, interrupt handling in a driver →
c-kernel-interrupts-and-deferred-work.

## Workflow
1. **Find the sanctioned interface first**, in this order: a subsystem API (libgpiod,
   i2c-dev, spidev), then sysfs/configfs, then a driver-specific ioctl, and only last UIO
   or `/dev/mem`. Each step down trades safety for capability — record which you chose.
2. **Open with the right flags**: devices often need `O_RDWR | O_EXCL` (a second opener
   corrupts state); add `O_NONBLOCK` where the driver supports it and you need timeouts.
3. **Encode ioctls from the driver header only**: copy the `_IOR`/`_IOW` macros and struct
   definitions from the kernel or vendor header; never hand-write request numbers.
4. **Set permissions with udev, not chmod at boot**: match on subsystem and attributes, set
   `MODE`/`GROUP`, and ship the `.rules` file with the application package.
5. **Verify on hardware and in CI**: read-back every written value where the API allows,
   and test the permission path as the deployment user, not root.

## /dev and ioctl contracts
- A `/dev` node is a name bound to major:minor; the node's existence says nothing about
  whether the driver is functional — probe by opening and issuing a cheap query ioctl.
- ioctl request packs direction, size, magic, and number (`_IOWR('K', 0x21, struct foo)`);
  a size mismatch is the classic silent corruption — compile against the same header the
  driver exports.
- `ioctl` return conventions vary: some return 0/-errno, some the count; read the driver
  source once and wrap it in one checked helper per device.

## sysfs and configfs
- sysfs: one value per file; read `attr` files with `read_file` semantics, write with a
  single `write` of the whole string (append-then-close patterns lose data on some files).
- Files that vanish on device unbind: reopen on `ENOENT` rather than caching the fd forever,
  or watch with inotify → c-event-driven-io.
- configfs is create-object-then-set-attributes (mkdir + write attrs + `link`); never
  expect pre-existing files.
- Never parse sysfs for control if a netlink or ioctl API exists — sysfs has no
  transactional semantics.

## GPIO, I2C, SPI
- **GPIO**: use libgpiod (`gpio_v2` char device, `/dev/gpiochipN`). The legacy
  `/sys/class/gpio` export interface is deprecated — no line ownership, no interrupts
  without busy-polling. Request lines with a consumer label; handle `EBUSY` as "another
  driver owns it", not "retry forever".
- **I2C**: `/dev/i2c-N` with `I2C_SLAVE` (simple) or `I2C_RDWR` (combined transactions,
  repeated starts). `i2cdetect` scans; a NACK is `ENXIO`. Bus speed is a device-tree/board
  concern, not yours.
- **SPI**: `/dev/spidevB.C` with `SPI_IOC_WR_MODE`/`BITS_PER_WORD`/`MAX_SPEED_HZ`, then
  `SPI_IOC_MESSAGE` for full-duplex transfers. One `spidev` node must have exactly one
  owner — enforce with `O_EXCL` or a lock file, because the kernel will happily interleave.
- All three return `EBUSY`/`ENODEV` on hot-unplug; treat every call site as restartable.

## UIO, VFIO, mmap
- **UIO**: a driver exposes its MMIO region and interrupt as `/dev/uioN` — `mmap` the
  region, `read` blocks on the interrupt. You are writing a userspace driver now: all
  concurrency and interrupt-context discipline is on you.
- **VFIO**: for PCI devices, requires the device bound to `vfio-pci` and IOMMU groups
  honored; this is the safe path to DMA-capable device access without a kernel driver.
- `mmap` of device memory needs `PROT_READ|PROT_WRITE` and usually `MAP_SHARED`; access
  only within the mapped size — a page-boundary touch is `SIGBUS`, not `EFAULT`.
- `/dev/mem` and `/dev/kmem` are disabled on production kernels (`CONFIG_STRICT_DEVMEM`);
  needing them is a design smell → prefer UIO/VFIO or write the driver → c-kernel-char-devices.

## Permissions and deployment
```udev
# 90-myaccel.rules — group instead of world-rw
KERNEL!("myaccel[0-9]*"), SUBSYSTEM=="misc", GROUP="hwaccess", MODE="0660"
```
- Ship udev rules in the package (`/lib/udev/rules.d`), put service users in the group,
  and for systemd services prefer `DeviceAllow=` over group membership → c-system-services.
- Never `chmod 666 /dev/x` in a startup script; that is the vulnerability review finding.

## Rules
- Never hand-encode an ioctl number or struct; include the driver's uapi header.
- Never use `/dev/mem` when UIO, VFIO, or a subsystem API exists.
- Never use the legacy sysfs GPIO export API in new code; use libgpiod.
- Never assume a device node implies a working driver; probe with an open plus a query.
- Never grant world-writable device permissions; use a group and udev.
- Always handle `ENODEV`/`EBUSY` on hot-pluggable buses as a normal, recoverable state.

## Done when
- The application runs as an unprivileged deployment user with only the udev-granted
  permissions (verified with `id` and a clean login).
- Every ioctl is issued through a helper compiled against the driver's uapi header.
- Bus transactions read back or verify state where the API allows; a scripted fault-injection
  (unplug/replug) recovers without restart.
- No `chmod 666`, no `/dev/mem` reference, and no sysfs GPIO export remains in the tree.
- udev rules and (if applicable) systemd `DeviceAllow=` ship in the package.
