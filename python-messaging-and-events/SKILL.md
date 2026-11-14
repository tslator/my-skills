---
name: python-messaging-and-events
description: Use when producing and consuming messages for event-driven processing. Covers Kafka/RabbitMQ/Redis-streams patterns, consumer groups, at-least-once semantics, dead-letter handling, schema evolution. Not for job queues (see python-background-jobs), in-process observer patterns (see python-design-patterns).
---

# Python Messaging and Events

## Scope
In: broker choice, topic/queue and consumer-group design, producer patterns (idempotence, outbox), at-least-once consumption, dead-letter handling, event schema evolution.
Out (see other skills): job queues and workers → python-background-jobs; in-process observer → python-design-patterns; codec mechanics → python-data-serialization; outbox transaction side → python-relational-database-access.

## Workflow
1. **Pick the broker by need:** Kafka for high-throughput replayable logs (per-key ordering, reprocessing history); RabbitMQ for routed task-like messaging (topic exchanges, per-message ack); Redis Streams for small Redis-native stacks. Need to reprocess history → a log, not a queue.
2. **Separate events from commands.** Events are past-tense facts (`OrderShipped`) with independent consumer groups; commands are imperatives (`ProcessShipment`) with exactly one handling group. Never mix both semantics on one topic.
3. **Envelope every message:** `{"id": uuid, "type": "OrderShipped", "schema_version": 2, "occurred_at": …, "correlation_id": …, "producer": "shipping", "data": {…}}`. Partition/key = the entity consumers need ordering on (`order_id`) — keyless messages lose per-entity order.
4. **Producers assume at-least-once:** enable idempotent production (Kafka `enable_idempotence`). When an event must not be lost alongside a DB write, use a **transactional outbox** — event row written in the same transaction, relay publishes (see python-relational-database-access). Publish-then-write and write-then-publish both lose messages on crash.
5. **Consumers ack manually, after processing**, and are idempotent on message `id` (dedupe store with TTL) because rebalances redeliver. One consumer group per independent concern; scale instances within a group. Keep per-message work under a stated budget — longer work hands off (see python-background-jobs).
6. **Poison messages go to a DLQ**, not into a crash loop: after N failures (or any deserialization error) route to the dead-letter topic/queue with failure-reason headers. The DLQ is monitored and replayable with a tool that re-emits corrected messages. Never silently skip, never block a partition forever.
7. **Schema evolution is additive-only:** new optional fields fine; renames/ removals mean a new `schema_version` plus a dual-write or transform window. Consumers ignore unknown fields (see python-data-serialization).
8. **Verify**: container-backed tests (see python-integration-testing) prove duplicate delivery has one effect, poison messages land in the DLQ, and killing a consumer mid-partition loses nothing and duplicates nothing that dedupe can't absorb.

## Consumer loop shape
```python
for msg in consumer:                              # manual commit mode
    try:
        event = Envelope.model_validate_json(msg.value)   # unknown fields ignored
        if not seen(f"evt:{event.id}"):                    # dedupe, TTL store
            handle(event)
        msg.ack()                                          # ack AFTER processing
    except (ValidationError, HandleError):
        if msg.delivery_count >= 3:
            dlq.publish(msg, reason=exc)                   # monitored, replayable
            msg.ack()
        else:
            msg.nack(retry=True)
```

## Broker choice
| Need | Broker |
|---|---|
| Replay history, very high throughput | Kafka |
| Routing rules, per-message ack semantics | RabbitMQ |
| Already run Redis, modest volume | Redis Streams |

## Transactional outbox (same commit as the business write)
```python
with session.begin():                          # one transaction, two effects
    repo.mark_shipped(order)
    outbox.insert(Envelope(type="OrderShipped", data={"order_id": order.id}))
# relay process polls outbox → publishes → marks sent; crash-safe by construction
```

## Rules
- No auto-ack in production consumers; ack only after the effect lands.
- Every consumer idempotent on message id; every producer idempotent or outboxed.
- Events past tense, commands imperative; one topic carries one semantic type.
- DLQ monitored with a demonstrated replay path; no silent skips, no permanent poison blocks.
- Schema changes additive; breaking changes ship a new `schema_version` with a migration window.

## Done when
- Every message type has a versioned envelope; partition keys chosen for required ordering.
- Duplicate-delivery test proves one effect; rebalance test proves nothing is lost.
- Poison message test shows DLQ routing, and a replay run succeeds after a fix.
- Broker choice justified in writing by replay/throughput/routing needs.
