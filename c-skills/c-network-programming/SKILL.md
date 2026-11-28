---
name: c-network-programming
description: Use when building socket-based clients and servers on Linux. Covers TCP and UDP socket setup, address resolution with getaddrinfo, connect and bind semantics, non-blocking and timeouts, keepalive and Nagle, shutdown versus close, common accept-loop structure. Not for scaling an event loop (see c-event-driven-io), local IPC choices (see c-inter-process-communication), protocol framing (see c-embedded-fieldbus-serial).
---

# Network Programming

## Scope
In: TCP/UDP socket setup, `getaddrinfo`, bind/listen/accept, connect and timeouts, socket
options, `shutdown` vs `close`, a correct accept loop.
Out (see other skills): epoll/io_uring scaling → c-event-driven-io, Unix sockets and pipes →
c-inter-process-communication, application framing and CRC protocols →
c-embedded-fieldbus-serial, signal plumbing → c-processes-and-signals.

## Workflow
1. **Resolve with `getaddrinfo`, never hand-pack addresses**: iterate the returned list and
   try each in order — that is what makes IPv4/IPv6 dual stack work.
2. **Set the socket up at creation**: `SOCK_STREAM | SOCK_CLOEXEC | SOCK_NONBLOCK` where
   applicable; retrofitting non-blocking with `fcntl` races a forked child.
3. **Client: connect with a timeout** — non-blocking connect plus `poll(POLLOUT)` plus
   `getsockopt(SO_ERROR)`; a bare blocking `connect` waits the kernel default (~2 min).
4. **Server: bind, `listen`, then loop `accept`** handling `EINTR`, `EAGAIN`, and per-
   connection errors without killing the loop.
5. **Tune deliberately**: `TCP_NODELAY` for request/response latency, `SO_KEEPALIVE` (with
   tuned probes) or application heartbeats for dead-peer detection — the 2-hour default
   keepalive detects nothing useful.
6. **Verify**: run both ends under `strace`, then test the failure trio: peer killed
   mid-stream, network unplugged, DNS returning a dead address.

## Setup and resolution
```c
struct addrinfo hints = { .ai_family = AF_UNSPEC, .ai_socktype = SOCK_STREAM };
struct addrinfo *res;
if (getaddrinfo("example.org", "https", &hints, &res) != 0) fail();
for (struct addrinfo *ai = res; ai; ai = ai->ai_next) {
    int fd = socket(ai->ai_family, SOCK_STREAM | SOCK_CLOEXEC | SOCK_NONBLOCK, 0);
    if (connect(fd, ai->ai_addr, ai->ai_addrlen) == 0 || errno == EINPROGRESS) break;
    close(fd);
}
freeaddrinfo(res);
```
- Server bind: `SO_REUSEADDR` before `bind` (restart without TIME-WAIT stall); iterate the
  `getaddrinfo` list with `AI_PASSIVE` for dual stack; `IPV6_V6ONLY` off to take v4 too.
- `listen(fd, backlog)`: backlog caps the completed-connection queue; 128 is a sane default.
- `accept4(fd, ..., SOCK_CLOEXEC | SOCK_NONBLOCK)` — never bare `accept` in a new program.

## Non-blocking and timeouts
```c
/* non-blocking connect completion */
if (connect(fd, addr, len) < 0 && errno == EINPROGRESS) {
    struct pollfd p = { .fd = fd, .events = POLLOUT };
    if (poll(&p, 1, 5000) <= 0) { close(fd); return timeout; }
    int err = 0; socklen_t n = sizeof err;
    getsockopt(fd, SOL_SOCKET, SO_ERROR, &err, &n);   /* 0 = connected */
}
```
- On a non-blocking socket, `read`/`write` returning `-1` with `EAGAIN`/`EWOULDBLOCK` means
  "not now"; `EINTR` means retry → c-posix-and-syscalls.
- `SO_RCVTIMEO`/`SO_SNDTIMEO` give blocking-mode deadlines without non-blocking plumbing —
  the cheapest fix for a client that must not hang.

## Options that matter
| Option | Why | Rule of thumb |
|---|---|---|
| `TCP_NODELAY` | kills Nagle's ~40 µs coalescing delay | on for request/response, off only for bulk streams |
| `SO_KEEPALIVE` + `TCP_KEEPIDLE/_CNT/_INTVL` | dead-peer detection | idle 60 s, 3 probes, 10 s apart — or app heartbeat |
| `SO_REUSEADDR` | restart without TIME-WAIT lockout | always before `bind` on servers |
| `SO_LINGER` with 0 | send RST instead of FIN on close | only when stale-peer state must die now |
| `IP_MTU_DISCOVER` | path-MTU blackhole debugging | leave default unless diagnosing stalls |

## Shutdown and close
- `close` on a socket with unread data sends RST and can discard your own queued data;
  `shutdown(fd, SHUT_WR)` sends FIN and drains properly — half-close is also how a request
  protocol says "no more coming".
- Write after the peer is gone: `SIGPIPE` kills you unless ignored → c-processes-and-signals,
  or use `send(..., MSG_NOSIGNAL)` and handle `EPIPE`.
- UDP: `send`/`recv` (or `sendto`/`recvfrom` unconnected); errors surface late or never —
  an ICMP port-unreachable only shows as `ECONNREFUSED` on a *connected* UDP socket.

## Rules
- Never hardcode `AF_INET` or pack `sockaddr_in` by hand in new code; use `getaddrinfo`.
- Never call `connect` without a timeout path in a client.
- Never let `accept`/`recv` `EINTR` or `EAGAIN` escape as a fatal error in the loop.
- Always use `MSG_NOSIGNAL` (or ignore `SIGPIPE`) on every TCP write.
- Always `freeaddrinfo` the list; always close the fd on every error branch of setup.
- Never assume `send` sent everything: loop over the remainder like any short write.

## Done when
- The client connects to both an IPv4-only and IPv6-only host in a test network and times
  out on a blackholed address within the configured deadline.
- The server survives: peer killed mid-stream, connect-then-immediate-close, and 1000
  sequential restarts without `EADDRINUSE`.
- Every socket is created with `SOCK_CLOEXEC`; `ls /proc/<pid>/fd` is stable across a load
  run (no descriptor leaks).
- `strace` shows `shutdown` before `close` on orderly server teardown, and no `SIGPIPE`
  default disposition exists in any socket-writing process.
