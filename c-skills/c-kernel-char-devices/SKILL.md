---
name: c-kernel-char-devices
description: Use when implementing a character device. Covers cdev and class setup, file_operations, ioctl command encoding and validation, copy_to_user and copy_from_user, unlocked_ioctl and compat, mmap of kernel memory, poll and async notification, refcounting on open. Not for platform binding and device tree (see c-kernel-platform-drivers), userspace-side access (see c-device-access-userspace), DMA setup (see c-kernel-memory-and-dma).
---

# Kernel Character Devices

## Scope
In: cdev/class/device setup, `file_operations`, ioctl design, user<->kernel copies, mmap of
kernel memory, poll/fasync, lifetime refcounting.
Out (see other skills): the userspace side → c-device-access-userspace, device-tree binding
of the device → c-kernel-platform-drivers, DMA buffers → c-kernel-memory-and-dma, locking
theory → c-kernel-synchronization, deferred work → c-kernel-interrupts-and-deferred-work.

## Workflow
1. **Prefer a subsystem over a char device**: if the hardware is a sensor, input device, or
   GPIO controller, use IIO/evdev/gpio → c-kernel-subsystem-frameworks. A raw char device
   is the right answer only for genuinely custom, single-consumer interfaces.
2. **Allocate dynamically**: `alloc_chrdev_region()` for the number range, `cdev_init` +
   `cdev_add`, then a `class_create()` + `device_create()` so udev makes the node →
   c-device-access-userspace for the matching udev rules.
3. **Make `struct file` the carrier of per-open state**: allocate in `->open`, stash in
   `file->private_data`, release in `->release`. Module unload must wait for all opens —
   `cdev_del` plus module refcounting handles that; never free state under an open fd.
4. **Design ioctls with the `_IOR`/`_IOW` macros** from `<linux/ioctl.h>`: direction,
   struct size, magic letter, sequential number. Never hand-pack the 32-bit request.
5. **Copy explicitly and validate everything**: `copy_from_user` before interpreting,
   `copy_to_user` for output; check sizes, enums, and that reserved fields are zero —
   userspace is hostile by default → c-secure-coding.
6. **Verify**: a small C test program exercises every ioctl (valid, boundary, garbage),
   `strace` shows the calls, and `rmmod` with the test program still open is refused.

## Skeleton
```c
static const struct file_operations foo_fops = {
    .owner          = THIS_MODULE,      /* pins the module while open */
    .open           = foo_open,
    .release        = foo_release,
    .read           = foo_read,         /* pread/pwrite variants if offsets matter */
    .write          = foo_write,
    .unlocked_ioctl = foo_ioctl,
    .compat_ioctl   = compat_ptr_ioctl, /* 32-bit userspace on 64-bit kernel */
    .poll           = foo_poll,
    .mmap           = foo_mmap,
};
```
- `->open` returns 0/-errno; everything after must pair allocations with `->release` even
  on early error paths.
- `read`/`write` may be called from multiple threads on one fd: state lives under a mutex →
  c-kernel-synchronization, and short transfers are legal — return the count you moved.

## ioctl contract
```c
#define FOIOCMAGIC 'F'
#define FOIOCGETSTATUS _IOR(FOIOCMAGIC, 0x01, struct foo_status)
#define FOIOCSETMODE   _IOW(FOIOCMAGIC, 0x02, struct foo_mode)

static long foo_ioctl(struct file *f, unsigned int cmd, unsigned long arg)
{
    struct foo_mode m;
    if (!access_ok((void __user *)arg, sizeof m))   /* pointer-sized args only */
        return -EFAULT;
    switch (cmd) {
    case FOIOCSETMODE:
        if (copy_from_user(&m, (void __user *)arg, sizeof m))
            return -EFAULT;
        if (m.version != 1 || m.reserved)          /* forward-compat hooks */
            return -EINVAL;
        return foo_set_mode(f, &m);
    default:
        return -ENOTTY;
    }
}
```
- Put a `__u32 version` (or size) in every struct and reject unknown values: it is the
  only way to evolve an ABI. `compat_ptr_ioctl` covers pointer packing on 32/64 mixes.
- `copy_from_user`/`copy_to_user` return bytes NOT copied (nonzero = fault); they can sleep
  — never call them holding a spinlock → c-kernel-synchronization.

## mmap and notification
- `->mmap`: call `vm_insert_page`/`remap_pfn_range` on memory you allocated for the
  lifetime of the *mapping*, not the fd — `->release` can run while pages are still
  mapped; refcount the buffer.
- `->poll`: `poll_wait(&dev->wait, pt, key)` then report `EPOLLIN|EPOLLOUT` from real
  state; wake with `wake_up_interruptible(&dev->wait)`; `fasync` for signal delivery.
- Blocking reads sleep on a wait queue with `wait_event_interruptible` — handle `-ERESTARTSYS`
  so signals work → c-processes-and-signals on the userspace side.

## Lifetime
- `cdev_add` before `device_create`; teardown in exact reverse: `device_destroy`,
  `class_destroy`, `cdev_del`, `unregister_chrdev_region`.
- `kref` the device state: one reference for the cdev, one per open; free only in the last
  put — `rmmod` during an open fd must be refused by `THIS_MODULE` owner, and hot-unbind
  must not free under readers → c-kernel-interrupts-and-deferred-work for flush ordering.

## Rules
- Never accept a userspace pointer or size without `access_ok`/bounded `copy_*_user`.
- Never hand-encode ioctl numbers; always `_IO*` macros with a unique magic.
- Never free buffers that an mmap or async op may still reference; refcount them.
- Never sleep (copy_to_user, kmalloc GFP_KERNEL, mutex) inside spinlock-held sections.
- Always set `.owner = THIS_MODULE` on the fops.
- Always return `-ENOTTY` for unknown commands, never 0.

## Done when
- The test program exercises every ioctl including garbage cmd/arg with correct errnos and
  no oops (`dmesg` clean) → c-kernel-debugging-tracing.
- `rmmod` is refused while the device is open; unbind with no opens frees everything
  (kmemleak clean).
- Concurrent openers on one fd pass a stress test with no torn state.
- mmap'd region survives fd close until munmap; a 32-bit compat test passes on 64-bit.
- udev creates the node with the intended group/mode → c-device-access-userspace.
