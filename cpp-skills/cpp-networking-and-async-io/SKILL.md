---
name: cpp-networking-and-async-io
description: Use when building C++ network clients and servers or event-driven I/O on Linux. Covers socket programming, epoll and event loops, coroutine-based async I/O, Asio integration, timeouts and backpressure, TLS library selection, connection lifecycle. Not for process-boundary IPC (see cpp-processes-signals-and-ipc), protocol encoding and versioning (see cpp-serialization-and-protocol-handling), service integration (see cpp-linux-services-and-diagnostics).
---

# Networking and Asynchronous I/O

## Scope
In: socket setup and connection lifecycle on Linux, choosing the event-notification model, coroutine-based async I/O, Asio integration, per-operation timeouts and backpressure, TLS library selection.
Out (see other skills): Unix-socket and shm transport choice → cpp-processes-signals-and-ipc; message framing, schema, and wire versioning → cpp-serialization-and-protocol-handling; errno-to-error mapping and fd handle design → cpp-posix-resource-wrappers; systemd socket activation and health surfaces → cpp-linux-services-and-diagnostics; in-process executor design → cpp-concurrency-and-coroutines.

## Workflow
1. **Size the concurrency model first**: below roughly ten connections (a client, a CLI tool), blocking sockets on dedicated threads are the right answer — do not reach for an event loop. At hundreds of connections or many idle ones, event-driven I/O is mandatory; epoll is the floor, io_uring or Asio sit above it.
2. **Set up sockets from `getaddrinfo`**, never `inet_addr`/`gethostbyname`: iterate the `addrinfo` list until connect succeeds (this gives IPv4/IPv6 fallback for free), create with `SOCK_NONBLOCK | SOCK_CLOEXEC`, connect with an explicit timeout, then set `TCP_NODELAY` unless profiling says otherwise.
3. **Choose the event model** from the table and record the choice with its reason; the model decides where timeouts and backpressure live.
4. **If Asio**: one `io_context` per worker thread; C++20 coroutine awaitables over callback towers; a strand (or a single-threaded context) instead of hand-rolled locks for per-connection state.
5. **Give every operation a deadline**: connect, each read, each write, and the TLS handshake get separate timeouts; a coroutine races the operation against a `steady_timer` and cancels the loser.
6. **Apply backpressure explicitly**: cap in-flight bytes per connection; when the cap is hit, stop reading from the source (or report would-block) rather than buffering without bound.
7. **Terminate TLS at the chosen library** (table): SNI, certificate verification, and ALPN on by default; no `insecure_skip_verify` escape hatch outside test code.
8. **Verify**: stall the peer with a fault injector (`tc netem` or a proxy that pauses) and confirm every timeout fires and connections close cleanly; loop connect-and-abort and check `/proc/self/fd` for leaked sockets.

## Event model selection
| Model | Pick when | Avoid when |
|---|---|---|
| blocking + thread-per-connection | under ~10 connections, simple client | many idle connections; thread and stack cost dominates |
| hand-rolled epoll | minimal dependencies, embedded Linux, full control | you also need timers, TLS, and coroutines — you will rebuild Asio |
| io_uring | kernel ≥ 5.10, high-throughput net/storage, team knows its pitfalls | hardened deployments that block io_uring via seccomp |
| Boost.Asio / standalone Asio | production default: coroutines, timers, TLS glue, portability | freestanding or exception-free builds |

## Socket setup and connect with timeout
```cpp
addrinfo hints{}; hints.ai_family = AF_UNSPEC; hints.ai_socktype = SOCK_STREAM;
// for each ai in getaddrinfo(host, port, &hints) result:
int fd = ::socket(ai->ai_family, SOCK_STREAM | SOCK_NONBLOCK | SOCK_CLOEXEC, 0);
if (::connect(fd, ai->ai_addr, ai->ai_addrlen) < 0 && errno == EINPROGRESS) {
    pollfd pf{fd, POLLOUT, 0};
    if (poll(&pf, 1, connect_timeout_ms) <= 0) { ::close(fd); continue; }
    int err = 0; socklen_t len = sizeof err;
    ::getsockopt(fd, SOL_SOCKET, SO_ERROR, &err, &len);
    if (err != 0) { ::close(fd); continue; }   // real connect failure
}
::setsockopt(fd, IPPROTO_TCP, TCP_NODELAY, &one, sizeof one);
```
Wrap the accepted descriptor in the move-only fd handle from cpp-posix-resource-wrappers before returning it; `accept4(..., SOCK_NONBLOCK | SOCK_CLOEXEC)` on the listener.

## Coroutine async I/O (Asio)
```cpp
asio::awaitable<void> session(tcp::socket sock) {
    asio::streambuf in, out;
    asio::steady_timer deadline(co_await asio::this_coro::executor);
    for (;;) {
        deadline.expires_after(std::chrono::seconds(30));
        // race the read against the deadline; whichever completes first wins
        auto [ec, n] = co_await asio::async_read(sock, in,
            asio::transfer_at_least(1), asio::redirect_error(asio::use_awaited));
        if (ec) break;                       // timeout, EOF, or reset ends the session
        process(in, out);                    // framing itself → cpp-serialization-and-protocol-handling
        co_await asio::async_write(sock, out, asio::use_awaited);
    }
}
```
- Buffers must outlive the `co_await`: keep them in the coroutine frame or a connection object, never in a temporary — the dangling-buffer await is the classic async bug.
- One connection equals one object owning its socket, buffers, and timer; cancellation propagates by cancelling that object's executor, not by flags.
- Backpressure: stop issuing reads while unwritten bytes exceed the high-water mark; resume after writes drain.

## TLS library selection
| Library | Pick when | Watch out for |
|---|---|---|
| OpenSSL (or Asio's `ssl` wrapper over it) | default choice; ecosystem glue, ALPN, session resumption | error-queue hygiene; `SSL_ERROR_SYSCALL` vs `SSL_ERROR_ZERO_RETURN` must map to distinct outcomes |
| Botan | no-OpenSSL policy, clean C++ API, smaller audit surface | fewer integration examples; verify the version you pin supports the TLS features you need |
| kernel/upstream proxy (stunnel, sidecar) | the service should not do crypto at all | loses client-cert visibility unless the proxy forwards it |

## Rules
- Never block an event-loop thread: no blocking `read`/`write`, `sleep`, or DNS resolution inside the loop or between `co_await` points.
- Never connect without a timeout and never leave a socket blocking after setup; `SOCK_NONBLOCK` at creation, not `fcntl` afterwards.
- Never ship a TLS context with verification disabled or with a wildcard hostname check outside tests.
- Never let an unbounded receive buffer exist: every read path has a per-connection byte cap and a deadline.
- Never destroy a connection object while an operation on it is pending; cancel and drain first, or keep the object alive via `enable_shared_from_this` discipline.
- Prefer one `io_context` per thread with coroutines over shared state plus mutexes; cross-thread handoff goes through strands.
- Never assume `accept` returns one connection per `POLLIN` on a listener; loop until `EAGAIN`.

## Done when
- The event-model choice (blocking / epoll / io_uring / Asio) is written down with the connection-count rationale from step 1.
- Every connect, read, write, and handshake path has a timeout; a stalled-peer test (`tc netem` or pausing proxy) shows each one firing and closing cleanly.
- A connect-and-abort loop of 1000 iterations leaves `/proc/self/fd` count unchanged.
- TLS connections verify certificates with SNI and ALPN configured; grep shows no verification-disabled options outside test targets.
- A per-connection high-water mark is enforced and a test proves a slow reader stops the read pump instead of growing memory.
