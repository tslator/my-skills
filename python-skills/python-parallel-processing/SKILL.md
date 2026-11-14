---
name: python-parallel-processing
description: Use when using threads or processes for concurrent workloads. Covers GIL decision-making, ProcessPoolExecutor vs ThreadPoolExecutor, multiprocessing pitfalls, shared-state avoidance. Not for asyncio I/O concurrency (see python-async-programming), profiling first (see python-performance-optimization).
---

# Python Parallel Processing

## Scope
In: GIL decision-making, ThreadPool vs ProcessPool selection, multiprocessing pitfalls, shared-state avoidance, pool failure handling.
Out (see other skills): single-process I/O concurrency → python-async-programming; profiling and optimization order → python-performance-optimization; distributing work across machines → python-background-jobs.

## Workflow
1. **Profile before parallelizing** (see python-performance-optimization): confirm whether the bottleneck is CPU burn or I/O waiting — the answer picks the mechanism (table below).
2. **GIL decision:** CPU-bound Python → threads gain nothing → `ProcessPoolExecutor`. Blocking I/O → `ThreadPoolExecutor` (or asyncio). C-extension work that releases the GIL (numpy, compression) → threads may scale — measure, don't assume.
3. **Executor discipline:** `with` the pool; `max_workers` = `cpu_count()` for CPU work or a measured bound for I/O — never unbounded. Many small tasks? Set `chunksize` — per-task IPC overhead dominates below a few milliseconds. Results come back as return values; that is the design, not a limitation.
4. **Avoid shared state.** Pass arguments, return results; there is no shared mutable object across processes. Threads: prefer queues over locks; a lock only for a small invariant, with a documented acquisition order. Large arrays that truly must be shared → `shared_memory`/numpy (see python-scientific-computing).
5. **Multiprocessing pitfalls, pre-empted:** worker functions are top-level and picklable (no lambdas/closures); keep the `if __name__ == "__main__":` guard; run tests under **spawn** semantics (macOS/Windows default) so fork-hiding bugs surface; open DB/HTTP clients **inside** the worker (inherited connections and locks are corrupt after fork); avoid daemon processes — non-daemon + orderly shutdown cleans up reliably.
6. **Failure semantics:** a killed child raises `BrokenProcessPool` — catch it, rebuild the pool, and make tasks idempotent so retry is safe. Hangs: bound each wait with `future.result(timeout=…)` and restart the pool; killing a running process is the only real cancel.
7. **Verify**: a small recorded benchmark proves the speedup on realistic data; a race-hunting test runs with `max_workers=2`; the suite passes under the spawn start method.

## Decision table
| Bottleneck | Use |
|---|---|
| CPU-bound Python bytecode | ProcessPoolExecutor |
| Blocking I/O (legacy clients, files) | ThreadPoolExecutor / asyncio |
| GIL-releasing C work (numpy, gzip) | Threads — measure first |
| Many concurrent network calls, new code | → python-async-programming |

## Pool pattern
```python
def render(doc: Path) -> Pdf: ...            # top-level, picklable, opens own client

with ProcessPoolExecutor(max_workers=os.cpu_count(),
                         mp_context=get_context("spawn")) as ex:
    pdfs = list(ex.map(render, docs, chunksize=32))   # chunksize beats IPC overhead
```

## Worker-local resources
```python
def init():  _client = httpx.Client(...)     # opened per worker, after spawn
def fetch(uid): return _client.get(...)      # never inherit a pre-fork connection
```

## Broken-pool recovery
```python
try:
    return future.result(timeout=60)
except BrokenProcessPool:
    pool = rebuild_pool()                    # tasks are idempotent → safe retry
    return retry(task)
```

## Rules
- No threads for CPU-bound Python code — processes or hand off (see python-async-programming).
- No unbounded worker counts; no per-task work below ~1 ms without chunking.
- Worker functions top-level and picklable; `__main__` guard present.
- No shared mutable state across processes; no pre-fork connections inherited by workers.
- `BrokenProcessPool` is caught and the pool rebuilt; tasks are idempotent.

## Done when
- Executor choice is justified by profile evidence; the speedup benchmark is recorded.
- Picklability and spawn-context tests pass; races tested at `max_workers=2`.
- No module-level connections inherited by workers.
- Broken-pool and per-task timeout paths are covered by tests.
