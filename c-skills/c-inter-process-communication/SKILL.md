---
name: c-inter-process-communication
description: Use when processes must exchange data. Covers pipes and FIFOs, Unix domain sockets, shared memory setup and mapping, POSIX and System V message queues and semaphores, memory barriers across processes, serialization and framing choices. Not for TCP and UDP sockets (see c-network-programming), in-process synchronization (see c-concurrency-and-atomics), readiness notification (see c-event-driven-io).
---

# Inter-Process Communication

## Scope
In: pipes and FIFOs, Unix domain sockets (including fd passing), shared memory setup and
mapping, POSIX and System V queues and semaphores, cross-process ordering, framing.
Out (see other skills): TCP/UDP → c-network-programming, mutexes inside one process →
c-concurrency-and-atomics, poll/epoll integration → c-event-driven-io, signal plumbing →
c-processes-and-signals.

## Workflow
1. **Pick the smallest channel that fits**: pipe for a one-shot producer/consumer, FIFO or
   Unix socket for named or bidirectional local traffic, shared memory only when a measured
   copy cost justifies it — every shared-memory design re-invents a protocol.
2. **Define the message contract before the code**: framing (length prefix or delimiter),
   byte order, version field, and max message size. Unframed byte streams rot the moment
   two writers share a channel.
3. **Set up lifetime first**: who creates, who unlinks, what happens on crash. Prefer
   `memfd_create` or abstract-namespace sockets so nothing outlives the session; anything
   under `/dev/shm` or `ftok` survives a reboot of your logic.
4. **Order shared-memory access with explicit synchronization**: a semaphore or a futex
   guards the region; publish with release stores and consume with acquire loads exactly as
   with threads → c-concurrency-and-atomics.
5. **Verify**: kill each side at every stage (open, half-write, mid-map) and confirm the
   survivor detects it — EOF, `EPIPE`, zero-length read, or `SEM_UNDO` release — and no
   object leaks (`ipcs`, `ls /dev/shm`).

## Channel selection
| Channel | Direction | Boundaries | Watch out |
|---|---|---|---|
| `pipe` | parent↔child, half-duplex | 64 KiB default buffer | `write` ≤ `PIPE_BUF` (4096) is atomic; larger is not |
| FIFO | unrelated processes | named in fs | opening blocking for write waits for a reader — open `O_NONBLOCK` or open read-side first |
| Unix socket | bidirectional, unrelated | filesystem path or abstract | `SO_PEERCRED` authenticates the peer; fd passing is unique to this channel |
| Shared memory | both | your protocol | no built-in notification or framing; pair with `eventfd` or semaphores |
| POSIX mq / SysV ipc | both | kernel objects | legacy `ftok` namespaces collide; prefer POSIX names or Unix sockets |

## Pipes, FIFOs, Unix sockets
```c
int fds[2]; pipe2(fds, O_CLOEXEC);            /* always pipe2, never bare pipe */
mkfifo(path, 0600);                            /* then open with O_NONBLOCK on writer */
int s = socket(AF_UNIX, SOCK_STREAM | SOCK_CLOEXEC, 0);
struct sockaddr_un a = { .sun_family = AF_UNIX };
snprintf(a.sun_path, sizeof a.sun_path, "%s", path);   /* limit: ~108 chars */
```
- `SOCK_SEQPACKET` on a Unix socket gives message boundaries for free — prefer it over
  hand-rolled framing when both ends are yours.
- Passing a descriptor: `sendmsg` with an `SCM_RIGHTS` cmsg carrying the fd; the receiver
  must call `recvmsg` with room for the cmsg or the fd is silently closed.
- `SO_PEERCRED` on `accept` yields the peer's uid/pid — cheap local authentication; never
  trust the path permissions alone if the socket sits in a shared directory.

## Shared memory
```c
int fd = memfd_create("ring", MFD_CLOEXEC);
ftruncate(fd, RING_SIZE);
void *p = mmap(NULL, RING_SIZE, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
```
- `memfd_create` (or `shm_open`) plus `ftruncate` before `mmap` — mapping a zero-length or
  too-short object is `SIGBUS` on first touch, not an `mmap` error.
- Pass the memfd over a Unix socket instead of a name: no unlink races, no leftovers.
- The mapping is not synchronized: guard regions with a `pthread_mutex` placed *inside* the
  shared region (`PTHREAD_PROCESS_SHARED`), or build lock-free rings with release/acquire
  atomics — plain `volatile` publishes nothing → c-concurrency-and-atomics.
- `msync` matters only for file-backed maps you want durable; anonymous/memfd maps vanish
  with the last unmap.

## Queues and semaphores
- Prefer `mq_open`/`mq_send` (POSIX, named, pollable via `mq_getattr` + `O_NONBLOCK`) over
  System V `msgget`; SysV objects live in a global namespace and survive your process.
- SysV semaphores with `SEM_UNDO` release your adjustment if you crash — the one feature
  worth keeping there; POSIX named semaphores (`sem_open`, `sem_post` is async-signal-safe)
  are simpler and map cleanly to cleanup policy.
- Whatever you choose, one process owns creation and cleanup (`sem_unlink`, `mq_unlink`,
  `shm_unlink`) — unlinking right after open gives automatic lifetime.

## Rules
- Never share a pipe or socket between unrelated writers without framing or `SOCK_SEQPACKET`.
- Never use shared memory without a named synchronization object and a documented protocol.
- Never leave `ftok`/SysV objects to outlive the session without a cleanup owner.
- Always `ftruncate` before `mmap`, and check the returned pointer against `MAP_FAILED`.
- Always size messages under `PIPE_BUF` if atomicity is assumed, or add explicit locking.
- Never parse a peer's bytes without a length bound; a hostile local peer is still hostile.

## Done when
- The chosen channel matches the requirements table and the message contract (framing,
  version, max size) is written down in the code or a header.
- Kill-the-peer tests pass for each side at each stage: survivor sees EOF/`EPIPE`/zero read
  and exits cleanly.
- `ipcs -a` and `ls /dev/shm` show no leftover objects after a full run and shutdown.
- Every shared-memory site names its synchronization object and its publish/consume orders.
- Concurrent writers under a stress loop produce no interleaved or torn messages.
