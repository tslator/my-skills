---
name: cpp-posix-resource-wrappers
description: Use when wrapping POSIX descriptors, mappings, processes, and other OS resources with explicit RAII semantics in C++. Covers file-descriptor wrappers and move-only handles, mmap and shm lifetimes, fork and exec safety, errno to error contract mapping, signal-safe boundaries. Not for general ownership design (see cpp-raii-and-ownership), process and IPC semantics (see cpp-processes-signals-and-ipc), service integration (see cpp-linux-services-and-diagnostics).
---

# POSIX Resource Wrappers

## Scope
In: move-only handle classes for file descriptors, mmap regions, and POSIX shared memory; the errno-to-error conversion point at the OS boundary; descriptor hygiene across fork and exec; the async-signal-safety contract every wrapper must honor.
Out (see other skills): smart-pointer and ownership-graph design → cpp-raii-and-ownership; exception-versus-error-code policy → cpp-error-handling; fork/exec/signal semantics → cpp-processes-signals-and-ipc; ioctl and sysfs device access → cpp-userspace-hardware-access; systemd and journald wiring → cpp-linux-services-and-diagnostics.

## Workflow
1. **Inventory the OS resources** the module touches: descriptors, mappings, shm ids, DIR streams, epoll/eventfd/timerfd handles. Each gets exactly one owner class; a bare `int fd` passed across module boundaries is the defect this skill prevents.
2. **Pick the wrapper form** from the resource table. Default is a move-only class holding the raw handle. Use `unique_ptr` with a custom deleter only when the resource fits pointer semantics; an mmap region does not, because the deleter needs the length.
3. **Fix the errno contract**: capture `errno` on the statement immediately after the failing call, convert once to `std::error_code`, never leak raw `errno` to callers. Whether the wrapper throws or returns an error type is decided by cpp-error-handling; this skill fixes only *where* the conversion happens.
4. **Make descriptors exec-safe at creation**: request `O_CLOEXEC`, `SOCK_CLOEXEC`, `EFD_CLOEXEC`, or `F_DUPFD_CLOEXEC` in the call that creates the descriptor; never patch with `fcntl(F_SETFD)` afterwards, because a concurrent thread can fork in between and leak the descriptor into the child.
5. **Guard the fork-after-lock hazard**: between `fork()` and `exec()` treat the child as signal context — no `new`, no mutex, no iostream; a lock held by another thread at fork time is never released in the child. If the child path needs the C++ runtime, the design is wrong → cpp-processes-signals-and-ipc.
6. **Declare the signal-safety contract**: any wrapper a signal handler can reach must use only async-signal-safe calls (destructors' `close`/`munmap` qualify; error formatting does not). Annotate such functions in the header.
7. **Verify**: run a 1000-iteration open/mmap loop and compare `/proc/self/fd` counts and RSS before and after; grep the tree for raw `close(`/`munmap(` outside wrapper destructors.

## Wrapper form by resource
| Resource | Wrapper | Release call | Notes |
|---|---|---|---|
| file/socket/epoll/eventfd fd | move-only `Fd` class | `close(fd)` | default-construct as closed (`-1`); `release()` for exec handoff |
| `DIR *` | move-only `Dir` | `closedir` | `readdir` results are invalidated by the next call |
| mmap region | `Mapping { void* ptr; size_t len; }` | `munmap(ptr, len)` | the length is part of the handle, never re-derived |
| POSIX shm segment | `ShmHandle` owning a `Mapping` | `shm_unlink` at open, `munmap` at destroy | see lifetime table below |
| `FILE *` from `fdopen` | move-only class, `fclose` | `fclose` | `fclose` closes the fd too; never also own it in an `Fd` |

```cpp
class Fd {
  int fd_ = -1;
public:
  Fd() = default;
  explicit Fd(int fd) : fd_(fd) {}
  ~Fd() { if (fd_ != -1) ::close(fd_); }
  Fd(const Fd&) = delete;  Fd& operator=(const Fd&) = delete;
  Fd(Fd&& o) noexcept : fd_(std::exchange(o.fd_, -1)) {}
  Fd& operator=(Fd&& o) noexcept {
    if (this != &o) { if (fd_ != -1) ::close(fd_); fd_ = std::exchange(o.fd_, -1); }
    return *this;
  }
  int get() const { return fd_; }
  explicit operator bool() const { return fd_ != -1; }
  int release() { return std::exchange(fd_, -1); } // caller now owns the fd
};
```

## errno-to-error mapping
| Situation | Rule |
|---|---|
| call returns failure | `int e = errno;` as the very next statement, then `std::error_code(e, std::generic_category())` |
| `EINTR` on read/write/poll | retry inside the wrapper by default; expose a raw variant only when the caller must observe interruption |
| `EAGAIN`/`EWOULDBLOCK` on a nonblocking fd | not an error — return a would-block status the event loop understands |
| `ENOSPC`, `EDQUOT` on write to shm or tmpfs | propagate; never silently truncate |
| crossing a module or library boundary | only `std::error_code` (or the project's result type) crosses; `errno` never does |

## mmap and shm lifetimes
| Hazard | Rule |
|---|---|
| `munmap` needs the exact length | store `len` in the handle; never `strlen` or `sizeof` a mapped region |
| shm mapped before `ftruncate` | `shm_open` → `ftruncate` → `mmap`, in that order; a zero-length mapping SIGBUSes on first touch |
| backing file shrinks under a file mapping | first touch beyond EOF is `SIGBUS`; `fstat` after mapping or manage the file yourself |
| name left behind in `/dev/shm` after a crash | `shm_unlink` immediately after `shm_open`; prefer `memfd_create` when no rendezvous name is needed |
| view handed out from a mapping | return `std::span`/`std::string_view` only with a documented lifetime tied to the `Mapping` → cpp-raii-and-ownership |

## Rules
- Never copy a handle: copy constructor and assignment deleted; a moved-from handle compares empty (`get() == -1`, `ptr == nullptr`).
- Never create a descriptor without a CLOEXEC flag at the creating call; `F_DUPFD_CLOEXEC` for dups.
- Never read `errno` more than one statement after the failing call, and never pass it across a module boundary.
- Never call `new`/`malloc`, `std::mutex`, `printf`, or iostreams between `fork` and `exec`.
- Never `munmap` without the stored length, and never `shm_unlink` after mapping when you could unlink at open.
- Never throw from a destructor; document which release errors are ignored (read-only `close` failures usually are).
- Prefer `release()` only at genuine ownership-transfer points (exec, C API handoff), never to "fix" a leak.

## Done when
- Every OS resource in the module is owned by exactly one wrapper class; grep finds no raw `int fd` members and no `close(`/`munmap(` outside wrapper destructors.
- A 1000-iteration construct/destroy loop leaves `/proc/self/fd` count and RSS unchanged.
- All wrapper failure paths yield `std::error_code` built from `generic_category`; no caller outside the wrapper reads `errno`.
- Grep shows every descriptor-creating call carries a CLOEXEC variant and no `F_SETFD, FD_CLOEXEC` patch-ups exist.
- Functions reachable from a signal handler are annotated and use only async-signal-safe calls.
