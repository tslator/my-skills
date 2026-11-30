---
name: python-background-jobs
description: Use when implementing queued, scheduled, or long-running application tasks. Covers Celery/RQ/ARQ patterns, idempotency, retries, cron/APScheduler scheduling, progress and cancellation. Not for in-process concurrency (see python-async-programming), event buses (see python-messaging-and-events).
---

# Python Background Jobs

## Scope
In: queue/worker stack choice, task design, idempotency, retry policy, scheduling, progress and cancellation.
Out (see other skills): in-process concurrency → python-async-programming; event buses and consumer groups → python-messaging-and-events; OS-level cron scripts → python-system-automation; exception taxonomy → python-error-handling.

## Workflow
1. **Pick the stack.** RQ/ARQ for simple Redis stacks (few moving parts; ARQ when workers are asyncio-native); Celery when routing, chains/chords, and beat are actually needed. Redis as broker unless durability demands RabbitMQ/Postgres-backed queues.
2. **Tasks are thin entry points:** decode the payload, call an application-layer function, return a small result. Payloads carry **ids, not objects** (< 1 KB) — re-fetch in the worker; stale serialized ORM state is the classic bug. Tasks live at stable module paths; renaming one means deploying the new name before retiring the old.
3. **Idempotency is mandatory** — the worker *will* run your task twice (visibility timeouts, redeploys). Dedupe on a business key with an atomic check-and-set (DB unique constraint or Redis `SET NX`), or make the effect absolute (set state, don't increment). Test: run twice, assert one effect.
4. **Retry by classification:** transient faults (network, 5xx, lock contention) retry with exponential backoff, max 3–5 attempts, then dead-letter/alert; permanent faults (validation, auth) raise the framework's no-retry signal immediately. Never blind-retry a task whose side effects aren't idempotent.
5. **Bound every task:** soft timeout (raise, clean up) plus hard kill; choose `acks_late`/requeue semantics consciously — assume at-least-once. Size worker concurrency to the work: threads/async for I/O, processes for CPU (see python-parallel-processing).
6. **Scheduling:** in-app schedules via Celery beat/APScheduler; plain cron for standalone scripts (see python-system-automation). Every scheduled job must be safe if it double-fires (lock or idempotency) and records last-run status observably (see python-logging-and-observability).
7. **Progress and cancellation:** tasks over ~30 s checkpoint progress (row field or cache key with TTL) for UI polling; cancellation is a cooperative flag checked at safe points — never assume instant stop.
8. **Verify**: double-run idempotency test per task; retry-classification test (transient retried, permanent rejected); tasks exercised in integration tests against the real broker (see python-integration-testing).

## Task skeleton
```python
@app.task(soft_time_limit=280, time_limit=300, max_retries=4)
def send_receipt(order_id: int) -> None:            # ids, not objects
    if not claim(f"receipt:{order_id}"):            # SET NX / unique constraint
        return                                       # second run: no-op
    order = orders.load(order_id)                    # fresh state
    for step in steps(order):
        checkpoint(order_id, step)                   # progress for the UI
        do(step)                                     # transient faults raise → retry
```
`claim()` uses the same TTL'd store as the cache layer (see python-nosql-and-caching) or a DB unique constraint.

## Retry classification
| Fault | Action |
|---|---|
| Network / 5xx / lock busy | retry with backoff |
| Validation / auth / not-found | no-retry signal → DLQ/alert |
| Repeated final attempt | dead-letter + alert, never silent |

## The mandatory double-run test
```python
def test_send_receipt_is_idempotent(db, worker):
    send_receipt(order.id); send_receipt(order.id)     # broker may redeliver
    assert mail.outbox.count(order.id) == 1
```

## Failure modes
- **Stale payload:** an ORM object is serialized into the message and the worker acts on values that changed hours earlier. Pass ids and re-fetch.
- **Retry storm:** unbounded retries on a downstream outage multiply load on the service that is already failing. Cap attempts and back off with jitter.
- **Double-fire schedule:** two beat or cron instances fire the same job after a deploy. The job's claim must make the second run a no-op.
- **Cancel that never lands:** the cancellation flag is written but no safe point reads it. Check it between steps, not only at the start.

## Decision rule: queue or call directly
Queue only when the work outlives the request, needs retries, or must not block the caller. A sub-second operation that the user waits on is a plain function call; a queue adds failure modes without benefit.

## Rules
- No ORM objects or large blobs in task payloads — ids only.
- Every task is double-run-tested idempotent, or marked at-most-once with a reason.
- No retry-everything policies; permanent faults fail fast to the DLQ.
- Soft + hard timeouts on every task; scheduled jobs safe against double-fire.
- Long tasks checkpoint progress and honor cooperative cancellation.

## Done when
- Double-run and retry-classification tests pass for every task.
- Timeouts configured; DLQ/alert path exists and fires in a test.
- Progress visible for tasks > 30 s; cancellation flag checked at safe points.
- Schedules registered with double-fire safety and last-run status observable.
