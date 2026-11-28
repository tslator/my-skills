---
name: arch-protocol-views
description: Use when documenting protocol handshakes, message ordering, correlation, acknowledgments, and error exchanges. Covers sequence and state notation choices for protocol detail. Not for business-level interaction semantics (see arch-sequence-diagrams), broker topology (see arch-event-driven-views).
---

# Create Protocol and Message-Exchange Views

## Scope
In: a protocol (transport, session, messaging, or application-level) whose
mechanics must be documented: handshakes, ordering, correlation,
acknowledgments, timeouts, and error exchanges.
Out (see other skills): business-level interaction between services →
`arch-sequence-diagrams`; topic/queue routing → `arch-event-driven-views`;
retry/circuit-breaker policy → `arch-resilience-views`; embedded bus timing →
`arch-timing-lifecycle-views`.

## Workflow
1. **Choose the notation by what the protocol is:**
   - *ordered exchange* (handshake, session setup, RPC framing) → sequence
     notation with strict vertical time;
   - *connection/session lifecycle* (states: idle, connecting, connected,
     draining) → state notation (see `arch-state-machine-diagrams` for
     semantics);
   - both are common for one protocol: a sequence view of the exchange plus a
     state view of the connection. Do not force one into the other.
2. **Name participants as protocol endpoints** (client, server, broker,
   relay), not as business services — the view is about the wire, and the same
   services may speak many protocols (see `arch-validate-cross-view` for when
   names must align with service views).
3. **Draw every message with its direction and role**: request, response,
   ack/nack, heartbeat, keepalive, close. Label with the actual message names
   from the spec or captures (`SYN`, `CONNECT`, `flow`, `DISCONNECT`), never
   paraphrases (see `arch-evidence-model`).
4. **Show correlation explicitly**: request/response pairs share an id
   (`corr=7`), async acks reference the message they acknowledge. Unmatched
   correlation is the root of timeout bugs; the diagram should make each
   correlation visible.
5. **Draw the failure exchanges, not just success**: nack, timeout with no
   reply, retransmission, abrupt close, and half-open states. A handshake view
   without the failed branch documents a protocol that does not exist.
6. **Annotate ordering and delivery assumptions**: what may arrive out of
   order, what must not, where retransmission duplicates messages, and which
   side detects loss (see `arch-event-driven-views` for broker-level delivery
   guarantees — this view is the wire level).
7. **Verify**: walk the spec or a packet capture top-to-bottom against the
   view; every message in the capture appears, and every message in the view
   has a spec section or capture line (see
   `arch-validate-implementation-evidence`).

## Sequence skeleton

```text
client                       server
  │ ── CONNECT (corr=1) ──────▶│
  │ ◀── CONNECT-ACK (corr=1) ──│
  │ ── PUBLISH (corr=2) ───────▶│
  │        ...t=10s no reply... │   timeout detected by client
  │ ── PUBLISH (corr=3) ───────▶│   retransmit, new corr
  │ ◀── DISCONNECT (reason=...) │
```

## Rules
- Never invent message names or field semantics; quote the spec version or
  cite the capture (see `arch-evidence-model`).
- Never collapse distinct protocol messages into one "request" arrow; the
  message granularity is the documentation (see `arch-sequence-diagrams` for
  business-level abstraction).
- Never omit timeout and close paths; they define real behavior more than the
  happy handshake does.
- Never mix protocol layers in one view (TCP-level and application-level in
  one timeline); separate views per layer (see `arch-viewpoints`).

## Done when
- Notation choice (sequence/state) matches the protocol's nature and is
  stated.
- Every message carries its spec-accurate name and correlation reference.
- Failure exchanges (nack, timeout, retransmit, close) are drawn.
- Ordering and delivery assumptions are annotated per message class.
