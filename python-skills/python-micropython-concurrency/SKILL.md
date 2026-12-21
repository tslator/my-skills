---
name: python-micropython-concurrency
description: Use when choosing timing or concurrent-execution behavior in MicroPython. Covers wrap-safe ticks, jitter, hard and soft IRQ contexts, allocation restrictions, shared state, scheduling, cooperative asyncio, and IRQ-to-coroutine signaling. Not for peripheral electrical setup (see python-micropython-peripherals), boot and deployment lifecycle (see python-micropython-device-workflow), or verification strategy (see python-micropython-testing).
---

# MicroPython Concurrency

## Scope
In: elapsed-time arithmetic, callback deadlines and jitter, hard versus soft
IRQ context, shared state, deferred callbacks, cooperative `asyncio`, and
IRQ-to-coroutine notification.
Out (see other skills): GPIO, pin routing and peripheral configuration →
python-micropython-peripherals; flashing, boot, REPL and reset lifecycle →
python-micropython-device-workflow; host/device test design and evidence →
python-micropython-testing.

## Workflow
1. **Identify the target and callback contract**: confirm the MicroPython port,
   firmware release, API, callback signature, `hard` default/support and
   available `asyncio` primitives. Do not copy callback behavior across ports.
2. **Choose the timing primitive**: use ticks for elapsed monotonic time, not
   `time.time()` or RTC values. Keep each comparison within half the tick
   counter's period and use the same millisecond or microsecond unit throughout.
3. **Classify callback execution**: identify hard IRQ, soft callback, scheduled
   callback, and event-loop work. Apply the smallest allocation and blocking
   budget allowed by the most restrictive context.
4. **Audit shared state**: identify every reader and writer. For a snapshot,
   publish from one context with a fixed-width scalar, a documented primitive,
   or a brief IRQ-masked section; a shared `volatile`-like habit is unavailable
   and unnecessary proof of safety.
5. **Choose notification, not arbitrary work, across contexts**: prefer
   `micropython.schedule` or `asyncio.ThreadSafeFlag` only where the target
   documents support and semantics. Keep events loss-tolerant when the
   primitive may coalesce notifications.
6. **Verify** under expected load: test rollover, IRQ bursts, queue-full
   behavior, loop blocking, callbacks during cleanup, low heap, and timing
   jitter → python-micropython-testing. Report observed timing rather than
   converting requested intervals into guarantees.

## Elapsed time and deadlines
```python
import time

start = time.ticks_ms()
deadline = time.ticks_add(start, 250)
expired = time.ticks_diff(time.ticks_ms(), deadline) >= 0
```
- Use `ticks_diff(new, old)` for subtraction and `ticks_add(base, delta)` for
  deadlines. Direct subtraction and `now >= deadline` break at rollover.
- A tick difference is unambiguous only while observations remain within half
  the counter period. Choose a deadline and polling cadence that satisfy this
  bound; do not use the pattern as a solution for arbitrary long durations.
- Never mix `ticks_ms()` and `ticks_us()` values or use tick values as
  wall-clock timestamps. Verify the port epoch and RTC state before using
  `time.time()`.
- Sleep and timer durations are requests. Interpreter work, allocation,
  garbage collection, IRQ load and contention all affect observed latency.
  Use a hardware timing facility when Python execution cannot meet the
  requirement and the target exposes one.

## IRQ and shared state
- In a hard IRQ the heap is locked. Do not allocate, format strings, print,
  perform file/network I/O, block, use float arithmetic, or allow unbounded
  integer growth.
- Prepare bound methods and other callback references before enabling an IRQ;
  obtaining a bound method can allocate.
- Allocate `micropython.alloc_emergency_exception_buf(...)` during normal
  execution where supported so hard-IRQ exceptions can be diagnosed.
- One Python statement is not an atomic transaction. `count += 1` can be a
  lost read-modify-write, and reading multiple fields may produce a torn
  snapshot.
- Where supported, protect a short local critical section by restoring the
  exact state returned from `machine.disable_irq()` with
  `machine.enable_irq(state)`. This is not a cross-core or general thread lock.
- Keep IRQ work bounded: acknowledge the event, publish a small fact or index,
  request deferred work, and return.

## Deferred callbacks and asyncio
- `micropython.schedule(callback, arg)` defers work until allocation is
  allowed, but its queue is finite. A full queue raises `RuntimeError`; there
  is no promised callback deadline and the schedule operation does not make
  arbitrary shared-state access safe.
- A Boolean scheduled or thread-safe flag may coalesce several source events.
  Use a counter or explicit loss-handling design when every event matters.
- MicroPython `asyncio` is cooperative. CPU-bound work, blocking reads and
  `time.sleep_ms()` on the event-loop thread block other coroutines.
- `await asyncio.sleep_ms(...)` yields; it does not promise exact resumption
  at the requested edge.
- Where available, `asyncio.ThreadSafeFlag` is the IRQ-to-coroutine signaling
  primitive; it can coalesce signals and supports one waiting task.
- Do not set a normal `asyncio.Event`, create tasks, or cancel tasks from an
  IRQ. A `micropython.schedule` callback is still not permission to manipulate
  normal event-loop objects from an interrupt-originated flow unless the
  target documentation explicitly provides that guarantee.

## Rules
- Never use direct tick subtraction or absolute tick comparison across a
  wrap boundary.
- Never claim an exact callback edge from an `await`, sleep, timer or schedule
  request.
- Never allocate, block, or perform I/O in a hard IRQ.
- Never treat IRQ masking as a cross-core or thread synchronization guarantee.
- Never treat coalesced notification as an event count.
- Never assume `hard`, `ThreadSafeFlag`, `schedule`, or IRQ behavior is
  identical across MicroPython ports.

## Done when
- The target and callback context are identified for every concurrent path.
- Tick arithmetic uses `ticks_diff`/`ticks_add` and respects the half-period
  bound; units and rollover tests are explicit.
- Hard-IRQ code has no allocation or blocking path, and shared state has a
  documented single-context, primitive, or brief-masking strategy.
- Deferred and `asyncio` signaling semantics, coalescing and queue limits are
  documented for the target, or the implementation is marked unverified.
- Relevant jitter, rollover, burst and queue-full cases are either observed on
  target or reported as unverified through python-micropython-testing.
