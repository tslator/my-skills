---
name: python-performance-optimization
description: Use when profiling code and improving execution time and memory use. Covers cProfile/py-spy, timing methodology, data-structure and algorithmic fixes, memory profiling, in-process caching. Not for parallelism as the remedy (see python-parallel-processing), I/O concurrency (see python-async-programming), database query tuning (see python-relational-database-access).
---

# Python Performance Optimization

## Scope
In: profiling methodology, timing benchmarks, algorithmic and data-structure fixes, memory profiling, in-process caching.
Out (see other skills): threads/processes as the remedy → python-parallel-processing; I/O concurrency → python-async-programming; SQL/query tuning → python-relational-database-access; array vectorization idioms → python-scientific-computing.

## Workflow
1. **No profile, no change.** Define the target metric first (p95 latency, total wall time, peak RSS), measure it end-to-end, and only then open a profiler.
2. **Pick the profiler by question** (table below). `cProfile` for pure-Python call cost; `py-spy` when you cannot restart the process or need production sampling.
3. **Fix in impact order:** algorithmic complexity first (quadratic scans, repeated sorts, N+1 access patterns), then data structures (set/dict membership instead of list scans, `deque` for queues), then batching, micro-optimization last and only when measured.
4. **Time honestly:** `time.perf_counter` over several runs, report median and spread, warm caches first; `timeit` only for micro-level claims. Record before/after numbers in the change description — an optimization without numbers is a guess.
5. **Memory:** `tracemalloc` snapshots to find what grew where; `objgraph` for leaks. Standard fixes: generators/streaming instead of materialized lists, chunked processing, `__slots__` for millions of small objects, investigate reference cycles with `gc` only after measuring.
6. **Cache in-process** with `functools.cache`/`lru_cache(maxsize=…)` for pure functions; TTL caches only with a stated staleness budget. Anything shared across processes goes to python-nosql-and-caching.
7. **Hand off when the profile says so:** hot spot is I/O wait → python-async-programming; CPU-bound and divisible → python-parallel-processing; time is inside SQL → python-relational-database-access.
8. **Verify**: the committed benchmark shows the target metric improved, and the full test suite is green.

## Profiler selection
| Question | Tool |
|---|---|
| Which functions burn CPU in my process? | `cProfile` + `pstats` (sort by cumulative) |
| Same, in prod / without code changes | `py-spy top` / `py-spy record` (flamegraph) |
| What allocated this memory, and where? | `tracemalloc` snapshot diff |
| Is this one line microseconds-faster? | `timeit` |

## Algorithmic red flags
- `x in list` inside a loop → build a `set` once
- `s += part` in a loop → `"".join(parts)`
- re-sorting or re-filtering per item → sort/group once (`itertools.groupby`, dict bucketing)
- fetch/parse per item where one batch call exists (N+1)
- materializing a full list to consume it once → generator

## Benchmark harness
```python
import statistics, time

def bench(fn, *args, runs=7) -> float:
    times = []
    for _ in range(runs):
        t0 = time.perf_counter()
        fn(*args)
        times.append(time.perf_counter() - t0)
    return statistics.median(times)     # report median, note the spread
```
Commit it next to the code it measures; paste `before → after (metric)` into the change description.

## Rules
- Every optimization change carries before/after numbers for one named metric.
- Never micro-optimize while an algorithmic fix remains in the hot path.
- Caches are bounded (`maxsize`) or have a stated staleness budget; no unbounded `cache()`.
- The benchmark script lives in the repo and is runnable by a fresh session.
- Correctness suite passes before and after; profiling overhead is excluded from timings.

## Done when
- Target metric defined up front and improved by a measured, recorded margin.
- Profiling evidence (flamegraph or pstats top-list) is attached and the fix targets the named hot spot.
- No unbounded caches; every new cache names its bound or TTL.
- Benchmark script committed and green; tests pass unchanged.
