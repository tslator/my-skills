---
name: c-event-driven-io
description: Use when one thread must serve many descriptors. Covers poll and epoll design, level versus edge triggered, io_uring basics and when it pays, timer and signal integration, backpressure and queue bounds, thread-per-core versus single loop decisions. Not for plain socket setup (see c-network-programming), thread pools (see c-threads-in-linux), RTOS event loops (see c-rtos-development).
---

# Event-Driven IO

## Scope
In: `poll`/`epoll` design, level vs edge triggering, `io_uring` basics and fit, timerfd and
signalfd integration, backpressure and queue bounds, loop architecture choices.
Out (see other skills): socket creation and options → c-network-programming, worker threads
and pools → c-threads-in-linux, RTOS schedulers → c-rtos-development, syscall-level fd
semantics → c-posix-and-syscalls, perf analysis of a stuck loop → c-performance-tracing.

## Workflow
1. **Choose the mechanism by scale**: `poll` is fine below ~50 fds and keeps code portable;
   `epoll` is the default Linux server; `io_uring` only when a measured syscall or copy cost
   justifies its complexity — it is a library-plus-protocol, not a drop-in.
2. **Give every fd a state object** before registering it: buffer, offset, and what "done"
   means. An event is a hint to check state, never a guarantee of readable bytes.
3. **Drain to `EAGAIN` on edge-triggered fds** and loop until a read returns 0 (EOF) or
   `EAGAIN`; a single read per EPOLLET event stalls the fd until the next edge, which may
   never come.
4. **Integrate timers and signals into the loop** with `timerfd` and `signalfd` — never a
   `SIGALRM` handler or a busy clock check → c-processes-and-signals.
5. **Bound every queue and buffer** and decide the overflow policy (drop, reject, apply
   backpressure by stopping reads) at design time.
6. **Verify**: run with 10× the expected fd count and a slow-consumer client; confirm no
   fd starves (fairness), no unbounded growth, and Ctrl-C exits the loop within the timeout.

## poll vs epoll
| | `poll` | `epoll` |
|---|---|---|
| Cost per wait | O(n) over watched set | O(active) |
| Good for | < ~50 fds, portability | long-lived many-fd servers |
| State | caller re-passes array | kernel keeps interest list |
| Modes | level only | level and edge |

```c
int ep = epoll_create1(EPOLL_CLOEXEC);
struct epoll_event ev = { .events = EPOLLIN, .data.fd = fd };
epoll_ctl(ep, EPOLL_CTL_ADD, fd, &ev);
struct epoll_event out[64];
int n = epoll_wait(ep, out, 64, timeout_ms);   /* -1/EINTR: retry */
```
- Level-triggered (default): event repeats while the condition holds — simple, one read per
  event is safe, but a busy fd can starve others.
- Edge-triggered (`EPOLLET`): event only on change — fewer wakeups, but demands non-blocking
  fds and drain-to-`EAGAIN` loops; write-readiness must not stay registered when idle.
- Closing an fd removes it from epoll sets; if a dup'ed fd is still open, re-arming is
  subtle — `EPOLL_CTL_DEL` before close when the fd may be shared.

## Timers, signals, wakeups
- `timerfd_create(CLOCK_MONOTONIC, TFD_NONBLOCK | TFD_CLOEXEC)` — one timer per periodic
  task; read the u64 count to re-arm. Monotonic so clock changes cannot skew timeouts.
- `signalfd` consumes blocked signals as readable events; block those signals process-wide
  with `pthread_sigmask` first, or the default disposition still fires → c-processes-and-signals.
- `eventfd(EFD_NONBLOCK | EFD_CLOEXEC)` is the cross-thread wakeup: a worker posts, the loop
  reads the counter. Never self-connect a UDP socket for this trick.

## io_uring in one screen
- Two rings (SQ/CQ) shared with the kernel: submit `read`/`write`/`accept` operations with
  `io_uring_prep_*`, call `io_uring_submit`, harvest completions with `io_uring_wait_cqe`.
- Completions may arrive out of order: every operation carries its own `user_data`.
- Buffers must stay alive until completion — the classic use-after-free; unregister with
  `io_uring_unregister_buf_ring`/cancel before freeing anything referenced.
- It pays for high-rate small I/O (storage, proxying); for a 200-socket chat server epoll is
  simpler and already fast enough. Check kernel version and seccomp policy before adopting.

## Scaling shape
- Single loop until one core saturates; then **thread-per-core**: one epoll per core,
  `SO_REUSEPORT` to spread accepts in the kernel, no shared connection state — locks and
  cross-thread messaging disappear → c-threads-in-linux.
- Keep the loop non-blocking: one DNS lookup, one `fsync`, one slow peer write in-line
  stalls every other client. Offload to a thread pool or `io_uring`, or bound and defer.
- Backpressure: when an outbound queue exceeds its bound, stop reading from that peer
  (`epoll_ctl` off `EPOLLIN`) — that is the mechanism the kernel gives you for free.

## Rules
- Never block inside the loop (no DNS, no `fsync`, no locks held across waits, no sleeps).
- Never assume an event means bytes available: always handle `EAGAIN` and EOF.
- Never register an fd with epoll without `O_NONBLOCK` set on it.
- Never leave write-readability registered when the send buffer is empty.
- Never grow a queue without a bound and a stated overflow policy.
- Never mix `poll` and `epoll` on the same fd set; pick one model per loop.

## Done when
- The loop serves the target fd count with CPU below budget and no fd starved (max wait
  time measured under load).
- A deliberately slow consumer triggers the documented backpressure path, not OOM.
- Timers fire via timerfd and signals via signalfd; no `SIGALRM` handlers remain.
- Ctrl-C exits within the shutdown timeout with all fds closed (valgrind/`/proc` check).
- The mechanism choice (poll/epoll/io_uring) is justified in the README by a number.
