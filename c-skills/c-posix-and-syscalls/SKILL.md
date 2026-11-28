---
name: c-posix-and-syscalls
description: Use when using POSIX and Linux system APIs directly. Covers file descriptors and open flags, read and write semantics, errno conventions and EINTR, fcntl and ioctl, stat and permissions, pollable descriptors, feature test macros for POSIX visibility. Not for portable stdio (see c-file-and-stream-io), process lifecycle (see c-processes-and-signals), device-specific access (see c-device-access-userspace).
---

# POSIX and System Calls

## Scope
In: file descriptors, `open`/`read`/`write` semantics, errno discipline, `fcntl`/`ioctl`,
`stat` and permissions, pollable descriptors, feature test macros.
Out (see other skills): stdio portability → c-file-and-stream-io, fork/exec and signals →
c-processes-and-signals, device ioctls and sysfs → c-device-access-userspace, sockets →
c-network-programming, mmap of device memory → c-device-access-userspace.

## Workflow
1. **Set visibility first**: put `#define _POSIX_C_SOURCE 200809L` (or `_GNU_SOURCE` for
   Linux-only APIs) before every include; a missing macro shows up as an implicit-declaration
   error, never as a link error.
2. **Open with the flags that encode the policy**: `O_CLOEXEC` unless the fd must survive
   exec; `O_NONBLOCK` when the caller cannot afford to sleep; `O_DIRECTORY` plus the `*at`
   family when resolving paths relative to a directory fd.
3. **Loop every short transfer**: `read`/`write` may return fewer bytes than asked; treat a
   return of `-1` with `EINTR` as "retry", not as failure.
4. **Check errno only on the error indication**: a return value (`-1`, `NULL`, nonzero)
   decides failure; errno is never reset to 0 by successful calls.
5. **Verify**: run under `strace` once to confirm the exact syscall sequence, flags, and
   retry behaviour matches the intent → c-debugging.

## Feature test macros
| Macro | Exposes |
|---|---|
| `_POSIX_C_SOURCE 200809L` | POSIX.1-2008 (`poll`, `strdup`, `pthreads`) |
| `_XOPEN_SOURCE 700` | POSIX plus XSI extensions |
| `_GNU_SOURCE` | everything glibc has, incl. `signalfd`, `epoll`, `memfd_create` |

Define them on the compiler command line (`-D_GNU_SOURCE`) so no file can forget them; the
first definition in a translation unit wins, and inconsistent values across files are UB.

## File descriptors and open
```c
int fd = open(path, O_RDONLY | O_CLOEXEC);          /* always O_CLOEXEC by default */
int dfd = open(dir, O_RDONLY | O_DIRECTORY | O_CLOEXEC);
int fd2 = openat(dfd, "sub/file", O_WRONLY | O_CREAT | O_EXCL | O_CLOEXEC, 0600);
```
- The `*at` variants (`openat`, `fstatat`, `unlinkat`, `renameat2`) close the TOCTOU hole of
  path-based calls and work on NFS-safe directory handles; prefer them in new code.
- `O_EXCL` guarantees creation-or-error; it is the only safe "does not exist" check.
- Duplicate a descriptor for exec handoff with `fcntl(fd, F_DUPFD_CLOEXEC, 3)`, never
  plain `dup2` (which leaks the fd into the child).
- `fstat(fd, ...)` after `open` validates you opened what you meant (inode identity,
  `S_ISREG`), because paths can be swapped between the two calls.

## read/write semantics
```c
ssize_t n;
for (;;) {
    n = read(fd, buf + got, want - got);
    if (n < 0 && errno == EINTR) continue;   /* signal interrupted: retry */
    if (n < 0) return -1;                    /* real error: errno is set */
    if (n == 0) break;                       /* EOF */
    got += n;
    if (got == want) break;                  /* short read handled */
}
```
- Short counts are normal on pipes, terminals, sockets, and after a signal; only O_DIRECT
  demands aligned full-block transfers.
- `write` returning short means "retry the remainder"; `pread`/`pwrite` add an offset
  without disturbing the file position, which makes them thread-safe on a shared fd.
- `fsync(fd)` flushes data; `fdatasync` skips metadata unless needed for retrieval; a
  durable directory entry needs `fsync` on the *directory* fd.

## fcntl, ioctl, stat
- `fcntl` toggles status flags (`F_GETFL`/`F_SETFL` for `O_NONBLOCK`), sets `FD_CLOEXEC`,
  and queries advisory locks; status flags are per-open-file-description, so a `fork`ed
  child shares them — set `O_NONBLOCK` late and explicitly.
- `ioctl` has no type checking: only call it with the exact request code the kernel header
  or driver documents → c-device-access-userspace. Never invent a request number.
- `stat`/`fstat`/`fstatat` report `st_mode` (type + permission bits), `st_uid`/`st_gid`,
  `st_ino`/`st_dev` (the pair is the true identity), and `st_mtim`. Compare identity by
  inode pair, never by path string.
- New file modes are masked by `umask`; pass the mode to `open`/`mkdir` and set the umask
  once at startup rather than post-fixing with `fchmod`.

## Pollable descriptors
Regular files are always "ready" in `poll`/`epoll` — polling them is a no-op that still
costs a syscall → c-event-driven-io. Real pollability belongs to pipes, sockets,
`eventfd`, `signalfd`, `timerfd`, and most character devices.

## Rules
- Never trust errno unless the call's documented error indication fired.
- Never omit `O_CLOEXEC` on a descriptor that could leak into a child process.
- Never treat `EINTR` as a failure; retry, or record why not.
- Never poll regular files for readiness.
- Never call `ioctl` with an undocumented request code or buffer size.
- Prefer the `*at` family over path-based calls whenever a directory fd is available.

## Done when
- Every translation unit using POSIX APIs compiles with explicit feature test macros and
  zero implicit-declaration warnings.
- All `read`/`write` sites handle short counts and `EINTR` (grep for unchecked calls).
- Every `open`/`socket`/`dup` site uses the CLOEXEC variant unless survival across exec is
  a documented requirement.
- A `strace -f` pass over the main flow shows the intended syscalls, flags, and retries.
