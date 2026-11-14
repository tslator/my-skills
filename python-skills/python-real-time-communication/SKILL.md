---
name: python-real-time-communication
description: Use when implementing bidirectional or streaming application communication. Covers WebSocket and SSE, streaming protocols, connection lifecycle and reconnect, backpressure. Not for request/response contracts (see python-api-development), async primitives (see python-async-programming), job queues (see python-background-jobs).
---

# Python Real-Time Communication

## Scope
In: WebSocket vs SSE choice, message envelope design, server connection lifecycle, client reconnect and resume, backpressure and slow consumers, fan-out.
Out (see other skills): HTTP request/response contracts → python-api-development; event-loop primitives → python-async-programming; durable queues → python-background-jobs; auth policy → python-application-security.

## Workflow
1. **Pick the transport by direction, not habit.** SSE for server→client only (event feeds, progress, token streams): plain HTTP, proxy-friendly, free reconnect via `Last-Event-ID`. WebSocket for genuinely bidirectional, low-latency exchange (chat, collaboration, games). One-way needs don't get a WebSocket; long-polling is the last resort.
2. **Envelope every message:** `{"v": 1, "type": "order.updated", "id": "m-812", "ts": …, "data": {…}}`. Unknown `type` → ignore and log, never crash — that is forward compatibility. JSON by default; binary (msgpack) only after profiling says so.
3. **Server lifecycle:** authenticate at connect (short-lived ticket in query or first message) with a timeout — unauthenticated sockets die. Heartbeat ping/pong plus a read timeout: dead connections are the norm. Track connections in a registry, each with its own bounded send queue; use close codes meaningfully (1000 normal, 1008 policy, 1011 internal); clean up in `finally`.
4. **Client reconnect:** exponential backoff with jitter, capped (1s → 30s). Resume, don't restart: SSE sends `Last-Event-ID`; WebSocket sends `last_seen` and the server replays from a bounded ring buffer (last N events / T seconds). Handlers dedupe on message `id` — replay means duplicates.
5. **Backpressure is a policy, not an accident** (snippet below): bounded per-connection queue; a slow consumer is either drained-with-gap-marker or disconnected (1013) — never an unbounded buffer that OOMs the server.
6. **State delivery guarantees per message class:** within a connection TCP orders and WS delivers at-most-once across reconnects unless ack+replay is added; say which types require app-level ack. Cross-process fan-out goes through a broker (see python-messaging-and-events, python-nosql-and-caching), then to local per-connection queues.
7. **Verify**: live-server tests with real client libraries (see python-integration-testing) — kill and reconnect mid-stream, assert replay + dedupe; a slow-consumer test proves memory stays bounded.

## Slow-consumer policy
```python
async def send(ws: WebSocketConnection, msg: bytes) -> bool:
    try:
        ws.out_queue.put_nowait(msg)            # bounded deque(maxlen=Q)
        return True
    except QueueFull:
        metrics.incr("ws.dropped")              # or: await ws.close(1013)
        return False                            # drain-with-marker vs disconnect: pick per feature
```

## Resume handshake
```python
# client → server, first frame after reconnect
{"v": 1, "type": "resume", "last_seen": "m-799"}
# server replays ring-buffer events after m-799, then flows live
```

## Transport choice
| Need | Use |
|---|---|
| Server→client event/progress/token stream | SSE |
| Bidirectional low-latency (chat, collab) | WebSocket |
| Reliable durable work hand-off | → python-background-jobs |

## SSE endpoint shape
```python
@app.get("/events")
async def events(request: Request, last_event_id: str | None = Header(None)):
    async def stream():
        for ev in feed.replay_and_follow(last_event_id):     # replay, then live
            yield f"id: {ev.id}\nevent: {ev.type}\ndata: {ev.json()}\n\n"
    return StreamingResponse(stream(), media_type="text/event-stream")
```

## Rules
- No unbounded send buffers — every connection queue is bounded with a stated slow-consumer policy.
- Every socket authenticates under a timeout; heartbeats and read timeouts are always set.
- Every client reconnects with jittered capped backoff and a resume token; handlers dedupe by message id.
- Handlers never raise on unknown message types; the envelope carries a version.
- Delivery guarantees (at-most-once vs ack+replay) documented per message type.

## Done when
- Transport choice recorded per feature with the direction rationale.
- Reconnect-replay-dedupe test passes against a live server; SSE uses `Last-Event-ID`.
- Slow-consumer test shows bounded memory under a stalled reader.
- Heartbeat, auth-timeout, and close-code policies implemented and exercised in tests.
