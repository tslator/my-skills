---
name: cpp-processes-signals-and-ipc
description: Use when implementing process control and IPC in C++ on Linux. Covers fork and exec and posix_spawn, signal handling and the self-pipe pattern, pipes, shared memory, Unix sockets, signal-safety constraints across process boundaries, exit-code handling. Not for RAII handle wrapper design (see cpp-posix-resource-wrappers), in-process threading (see cpp-concurrency-and-coroutines), socket networking (see cpp-networking-and-async-io).
---

# Processes, Signals, and IPC

## Scope
In: spawn-model selection, signal disposition and the self-pipe pattern, transport choice among pipes, shared memory, and Unix sockets, exit-status interpretation, and the async-signal-safety rules that bind every cross-process path.
Out (see other skills): fd and mapping wrapper classes → cpp-posix-resource-wrappers; threads, mutexes, in-process cancellation → cpp-concurrency-and-coroutines; TCP/IP sockets and event loops → cpp-networking-and-async-io; message framing and schema → cpp-serialization-and-protocol-handling; systemd supervision and sd-bus → cpp-linux-services-and-diagnostics.

## Workflow
1. **Choose the spawn model**: if the child only needs fd redirection and environment changes, use `posix_spawn` with file actions — it avoids the fork-after-lock hazard entirely. Choose `fork`+`exec` only when the child must call `setsid`, `setrlimit`, or fd setup that file actions cannot express; in a multithreaded parent the child path is then async-signal-safe calls only.
2. **Fix signal disposition at startup**: install handlers before spawning any thread; block the handled signals in worker threads with `pthread_sigmask` so exactly one thread (the one running the poll loop) receives them.
3. **Keep handlers minimal**: the handler writes one byte to the self-pipe (or `sem_post`s a semaphore), saves and restores `errno`, and calls nothing else; all real work happens in the main loop.
4. **Choose the transport** from the table: pipe for a byte stream to a child, Unix `SOCK_STREAM`/`SOCK_SEQPACKET` for structured local messages, `shm_open`+`mmap` for bulk data, `eventfd` for wakeup notifications.
5. **Give shm a lifetime contract**: `shm_open` → `ftruncate` → `mmap` → `shm_unlink` immediately; the live mappings are the only real reference. A crash before unlink strands a file in `/dev/shm` — use a pid-scoped name with cleanup-on-startup, or `memfd_create` handed over `SCM_RIGHTS`.
6. **Interpret exit status, never assume**: `waitpid` in a `WNOHANG` drain loop; branch on `WIFEXITED`/`WEXITSTATUS` versus `WIFSIGNALED`/`WTERMSIG`; "child failed" and "child was killed" are different failures and get different recovery.
7. **Verify**: send `SIGUSR1` mid-run and confirm the loop reacts within one poll timeout; run 100 spawn/exit cycles and check `ps` for zero zombies; `kill -9` the process and confirm the shm cleanup policy leaves `/dev/shm` clean.

## Spawn model selection
| Need | Use | Why |
|---|---|---|
| exec a program with redirected fds/env | `posix_spawn` + `posix_spawn_file_actions_t` | no address-space copy, no lock hazard, fd ops run post-fork safely |
| `setsid`, `setuid`, rlimits, chdir before exec | `fork` + `exec` | full control; child path must stay async-signal-safe |
| many short-lived children | `posix_spawn` in a supervisor, or a warm worker pool | fork cost of a large parent dominates |
| child needs `malloc`, iostreams, or logging before exec | none — redesign | locks held by other threads at fork time are never released in the child |

## Self-pipe pattern
```cpp
static int g_sigpipe[2];                    // pipe2(g_sigpipe, O_NONBLOCK | O_CLOEXEC)
static void handler(int) {                  // async-signal-safe: write() only
    int saved = errno;
    char b = 1;
    [[maybe_unused]] ssize_t n = ::write(g_sigpipe[1], &b, 1);
    errno = saved;
}
// main loop: drain, then act in full context
pollfd pf{g_sigpipe[0], POLLIN, 0};
while (poll(&pf, 1, timeout_ms) > 0) {
    char buf[64];
    while (::read(g_sigpipe[0], buf, sizeof buf) > 0) {}
    handle_signals();                       // log, flush, shut down
}
```
Omit `SA_RESTART` for syscalls you *want* interrupted with `EINTR` (e.g., `read` on a draining socket); ignore `SIGPIPE` or set `MSG_NOSIGNAL` on every write.

## Async-signal-safe boundary
| Allowed in a handler | Never in a handler |
|---|---|
| `write`, `read`, `close`, `_exit`, `kill`, `sigaction`, `sem_post`, `poll` | `malloc`/`free` (hence `new`, `std::string`), `printf` family, iostreams, `std::mutex`, `pthread_create`, `exit()`, `std::throw` |
| rule: if a call is not on the POSIX async-signal-safe list, the handler cannot reach it — not directly, not through a logging helper | a handler longer than a few lines means the self-pipe is being bypassed |

## Transport selection
| Transport | Message boundaries | Best for | Watch out for |
|---|---|---|---|
| pipe (`pipe2` with `O_CLOEXEC`) | none, byte stream | child stdout/stderr, simple handoff | 64 KiB default buffer; writer blocks when full |
| Unix `SOCK_STREAM` | none, but supports `SCM_RIGHTS`/`SCM_CREDENTIALS` | request/response between local daemons, fd passing | abstract namespace (`@name`) is Linux-only and invisible to filesystem permissions |
| Unix `SOCK_SEQPACKET` | yes, bounded datagrams | framed messages with no length prefix | size every receive buffer to the max packet |
| `shm_open` + `mmap` | none | bulk data, zero-copy sharing | carries no notification — pair with `eventfd` or a Unix socket |
| `memfd_create` + `SCM_RIGHTS` | none | private shm that dies with the last fd | receiver must map before use; Linux-only |

## Rules
- Never call `new`/`malloc`, lock a mutex, or use iostreams between `fork` and `exec`; if the child path needs them, switch to `posix_spawn`.
- Never do more in a signal handler than `write()` to the self-pipe or `sem_post()`; every handler saves and restores `errno`.
- Never leave `SIGCHLD` unhandled in a supervisor; drain with `waitpid(-1, &st, WNOHANG)` until it returns 0, or zombies accumulate.
- Never compare a `wait` status to 0; use the `WIF*`/`W*` macros so exit code 0 and death-by-signal stay distinct.
- Never `shm_unlink` late; unlink at open time — the name is a rendezvous point, not a lifetime handle. Never `ftruncate` a shm below an existing mapping's length (first touch beyond EOF is `SIGBUS`).
- Never block a handled signal in every thread; at least one thread must leave it unblocked or the signal is silently discarded.
- Prefer `SOCK_SEQPACKET` over hand-rolled framing on `SOCK_STREAM` when both endpoints are yours and messages are bounded.

## Done when
- Every spawn site uses `posix_spawn` or a documented `fork`+`exec` whose child path contains only async-signal-safe calls (grep-verifiable).
- Each installed handler is a few lines, writes to the self-pipe, and restores `errno`; no logging call appears inside any handler.
- A test delivers `SIGUSR1` during an idle `poll` and the action fires within one timeout; after 100 spawn/exit cycles `ps` lists zero zombies.
- Every shm path unlinks at open; after `kill -9`, the cleanup policy (pid-scoped name or memfd) leaves `/dev/shm` clean.
- Each spawn path has a test asserting distinct handling for nonzero exit code versus terminating signal.
