---
name: arch-event-driven-views
description: Use when modeling producers, consumers, brokers, topics, queues, and subscriptions. Covers event routes and delivery and ordering assumptions. Not for saga compensation logic (see arch-saga-views), request/response call maps (see arch-service-api-views).
---

# Create Event-Driven Architecture Views

## Scope
In: an event-mediated system — producers, brokers (or brokerless logs),
topics/queues, consumers, and the subscriptions that bind them.
Out (see other skills): request/response call maps → `arch-service-api-views`;
transaction compensation flows → `arch-saga-views`; retry/circuit-breaker
policy → `arch-resilience-views`; message payload semantics →
`arch-sequence-diagrams`.

## Workflow
1. **Distinguish the two topologies and draw the real one.**
   - *Pub/sub (topics)*: producers publish, any number of consumers
     subscribe; the broker fans out per subscription.
   - *Point-to-point (queues)*: one message, one consumer among a competing
     consumer group.
   Confusing a topic with a queue (or a consumer group with a subscriber)
   misstates delivery semantics; label each channel with its kind (see
   `arch-evidence-model`).
2. **Draw routes as producer → channel → consumer**, never producer directly
   to consumer; the channel is the decoupling and the failure point. Name
   channels exactly (`orders.created`, `order-events.#`) — wildcard patterns
   encode routing rules worth seeing.
3. **Annotate delivery and ordering assumptions per channel**: at-least-once /
   at-most-once / exactly-once-as-claimed, ordering guarantees (per-partition,
   none), retention, and consumer-group names. "Exactly once" without a
   transactional-outbox note is an assumption to flag (see
   `arch-review-assumptions`).
4. **Mark dead-letter paths**: DLQ/DMQ channels and which consumers' failures
   land there. A view without DLQs hides where poison messages accumulate.
5. **Show fan-out and fan-in counts where they matter**: one event with twelve
   subscribers is a blast-radius fact; a consumer subscribing to forty topics
   is a coupling fact (see `arch-large-diagrams` for splitting).
6. **Verify**: for each consumer, list the channels it actually subscribes to
   in config and diff against the view; for each channel, confirm at least one
   real producer and one real consumer (see
   `arch-validate-implementation-evidence`).

## Channel annotation template

| Label part | Meaning |
|---|---|
| `topic · fan-out 4` | pub/sub with four subscriber groups |
| `queue · competing ×3` | point-to-point, consumer group of 3 |
| `at-least-once · unordered` | delivery + ordering assumption |
| `retention 7d` | broker retention window |
| `→ DLQ orders.dlq` | dead-letter route |

## Rules
- Never draw a direct producer→consumer arrow to skip the broker; the broker
  is the point of the view (see `arch-service-api-views` for direct calls).
- Never label a channel "event bus" generically when the real names exist;
  names are what cross-view checks use (see `arch-validate-cross-view`).
- Never omit ordering assumptions on channels feeding stateful consumers;
  out-of-order events are a bug class, not a detail.
- Never present at-least-once delivery as exactly-once processing; consumers
  must be idempotent — say which ones are verified (see `arch-saga-views`).

## Done when
- Every channel is labeled topic vs queue, with delivery and ordering
  assumptions stated or flagged as unknown.
- Every producer→channel→consumer route traces to config or code.
- Dead-letter routes are shown for consumers that configure them.
- Fan-out/fan-in outliers relevant to the question are annotated.
