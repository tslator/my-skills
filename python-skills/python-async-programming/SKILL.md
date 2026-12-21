---
name: python-async-programming
description: Use when handling concurrent I/O in a single process with CPython asyncio. Covers event loops, tasks, structured concurrency, async primitives, and isolating blocking code. Not for CPU-bound work (see python-parallel-processing), WebSocket/SSE protocols (see python-real-time-communication), deferred work (see python-background-jobs), or MicroPython IRQ/cooperative runtime behavior (see python-micropython-concurrency).
---

# Python Async Programming

## Scope
In: event-loop usage, task management, structured concurrency, async primitives, isolating blocking code.
Out (see other skills): CPU-bound concurrency → python-parallel-processing; WebSocket/SSE protocols → python-real-time-communication; queued/deferred work → python-background-jobs; general context-manager discipline → python-resource-management; MicroPython ticks, IRQs and cooperative runtime behavior → python-micropython-concurrency.

## Workflow
1. **Confirm the runtime and tool**: MicroPython ticks, IRQ callbacks and
   cooperative event-loop behavior → python-micropython-concurrency. In
   CPython, use asyncio for many concurrent I/O waits (fan-out calls, many
   connections); CPU-bound → python-parallel-processing; restartable work →
   python-background-jobs.
2. **Structure by default.** Use `asyncio.TaskGroup` (3.11+): children are awaited, and the first failure cancels siblings and propagates as an `ExceptionGroup`. Bare `create_task` only when a task intentionally outlives the scope — and then keep a strong reference (unreferenced tasks get garbage-collected mid-flight).
3. **Cancellation is the contract.** Every `await` is a cancellation point: clean up in `finally`/`async with`; catch `CancelledError` only to re-raise. Timeouts via `asyncio.timeout(...)` context; `TimeoutError` is an expected branch, not a crash.
4. **Isolate blocking code.** One `requests.get` or `time.sleep` inside a coroutine stalls the whole loop — wrap blocking calls in `asyncio.to_thread` (or a dedicated executor) and prefer async-native drivers/SDKs.
5. **Primitives with limits:** `asyncio.Queue(maxsize=…)` for producer/consumer (bounded = backpressure); `Semaphore` to cap fan-out (e.g. 20 concurrent API calls); `Event` for one-shot signals; `Lock` for genuine invariants — but shared mutable state across tasks is a smell, pass messages instead.
6. **Gather semantics:** prefer TaskGroup over `gather` in new code; when partial results are wanted, `return_exceptions=True` and classify each outcome.
7. **One entry point:** a single `asyncio.run(main())` at the top level — no nested runs, no `get_event_loop()` sprinkled in libraries. Stream with async generators and close them properly (see python-resource-management).
8. **Verify**: tests on pytest-asyncio/anyio; dedicated cancellation and timeout tests (cancel mid-operation, assert cleanup ran); flake8-async (or equivalent) gates un-awaited coroutines and blocking calls in async defs.

## Fan-out with structure
```python
async def fetch_all(urls: list[str]) -> list[Response]:
    async with asyncio.timeout(10), asyncio.TaskGroup() as tg:
        sem = asyncio.Semaphore(20)
        tasks = [tg.create_task(fetch(u, sem)) for u in urls]
    return [t.result() for t in tasks]        # first failure cancels the rest

async def fetch(url, sem):
    async with sem:
        return await client.get(url)          # async client — never requests
```

## Blocking isolation
```python
rows = await asyncio.to_thread(legacy_db.query, q)   # sync lib stays sync, off-loop
```

## Cancellation-safe cleanup
```python
async def hold_lock_and_work():
    try:
        ...                                   # any await may raise CancelledError
    finally:
        await asyncio.shield(release_remote_lock())   # cleanup survives cancel
```

## Failure modes
- **Blocking library in disguise:** `async def` calls a sync HTTP client or a sync ORM query. The loop stalls with no error; detect with the lint gate and with latency that rises under load.
- **Lost fire-and-forget task:** a `create_task` result is discarded and the task is garbage-collected mid-flight or its exception is never retrieved. Store the reference and log its outcome.
- **Timeout around the wrong scope:** the timeout wraps the function that spawns tasks, so the children keep running after it fires. Put the timeout around the `TaskGroup` that owns them.
- **Swallowed cancellation:** a bare `except:` or `except BaseException:` catches `CancelledError`, which is a `BaseException` subclass since 3.8, and the task continues when it should stop. Catch narrowly and re-raise cancellation.

## Decision rule: threads or async
Use async when the work is many waits on network I/O inside one service. Use `to_thread` when a single blocking call must run beside async code. Use processes (python-parallel-processing) when the work is CPU-bound.

## Rules
- No bare `create_task` without a stored reference and a documented lifetime.
- Never swallow `CancelledError`.
- No blocking calls in coroutines — `to_thread` or an executor, full stop.
- Every await on external services sits inside a timeout.
- `asyncio.run` appears only at the entry point.

## Done when
- Fan-out uses TaskGroup with a timeout and a concurrency bound.
- Audit shows no blocking calls inside coroutines (lint gate active).
- Cancellation test proves resources are released mid-flight.
- Queues are bounded where producers can outrun consumers; tests green.
