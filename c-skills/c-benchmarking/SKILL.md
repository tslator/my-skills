---
name: c-benchmarking
description: Use when measuring performance repeatably or guarding against regressions. Covers criterion.c and google-benchmark harnesses, warmup and iteration design, variance and outlier handling, countermeasures against dead-code elimination, CI regression gates and baselines. Not for one-off profiling sessions (see c-performance-optimization), coverage thresholds (see c-code-coverage).
---

# Benchmarking

## Scope
In: harness choice, warmup and iteration design, defeating the optimizer, environment
control, statistics you can trust, and CI regression gates.
Out (see other skills): acting on a profile → c-performance-optimization, tracing a live
process → c-performance-tracing, coverage gates → c-code-coverage, unit tests → c-unit-testing.

## Workflow
1. **Pick a harness** from the table; record the choice in the build. Never time a shell
   loop with `time` — startup and fork cost dominate.
2. **Build like the release** (`-O2 -g`): `-O0` measures the register allocator, not the binary you ship.
3. **Consume every result** through an opaque sink (see Defeating the optimizer) or `-O2`
   deletes the code under test.
4. **Calibrate iterations**: pick N so one timed block lasts ~1 ms and a full repetition
   stays under ~1 s; never time a single iteration.
5. **Warm up, then repeat**: at least 10 repetitions; report median and MAD, never a mean.
6. **Control the environment**; stamp kernel, CPU, and compiler version into the output.
7. **Compare distributions**: interleave A/B/A/B in one session so drift hits both arms.
8. **Verify**: delete the call under test — the number must collapse, or you time the harness.

## Harness choice
| Situation | Harness | Why |
|---|---|---|
| C project on Criterion, or C-only build | criterion.c | `cr_bench` / `cr_bench_params`: warmup, iteration control, parameter sweeps, no C++ |
| C++ tooling acceptable | google-benchmark | built-in repetitions, median/MAD output, `DoNotOptimize`, byte counters |
| No third-party dependency (firmware) | hand-rolled `clock_gettime(CLOCK_MONOTONIC)` | ~40 lines; you own calibration and statistics |

Run criterion benches with `./bench --bench`; google-benchmark with
`--benchmark_min_time=0.05s --benchmark_repetitions=15 --benchmark_report_aggregates_only=true`.

## Harness example (criterion.c)
```c
#include <criterion/criterion.h>
#include <criterion/bench.h>
#include "widget.h"
/* opaque sink: the optimizer cannot prove this use is dead */
#define KEEP(x) asm volatile("" :: "r"((void *)(x)) : "memory")

cr_bench(parse_frame, {
    static const uint8_t buf[256] = { 0x01, 0x02 };
    Frame *f = parse_frame(buf, sizeof buf);
    KEEP(f); frame_destroy(f);
});
cr_bench_params(parse_n, (1, 64, 1024, 65536), {
    uint8_t *buf = calloc(cr_param, 1);
    KEEP(parse_stream(buf, cr_param));
    free(buf);
});
```
Hand-rolled equivalent: `clock_gettime(CLOCK_MONOTONIC)` around a calibrated inner loop;
sample per repetition, sort, report `a[n/2]` plus mean absolute deviation, drop warmup.

## Defeating the optimizer
- `-O2` deletes unused computation: pipe every result through
  `asm volatile("" :: "r"(result) : "memory")` or `benchmark::DoNotOptimize(result)`.
- A `static volatile` sink is portable but costs a store per iteration — distorts
  sub-microsecond loops.
- Never make the input `volatile` instead: you would measure code the shipped build never emits.

## Environment control
```bash
sudo cpupower frequency-set -g performance  # pin governor, kill frequency ramp
taskset -c 3 ./bench --bench              # pin to one physical core
setarch -R ./bench --bench                # disable ASLR for layout-sensitive work
perf stat -e instructions,cache-misses ./bench --bench
```
- Quiesce background load first; one noisy neighbor invalidates every number.
- Disable turbo if allowed; otherwise interleave A/B so both arms share thermal state.
- Pin away from busy hyperthread siblings; sibling load causes 10-30% swings.
- Stamp `uname -a`, CPU model, and `cc --version` into the output artifact.

## Statistics and comparison
- Report median + MAD (or p50/p95) over at least 10 repetitions; a mean hides bimodal
  cache-cold/warm runs that a median exposes.
- Smallest resolvable difference is ~2-3x observed MAD; a 2% delta inside a 3% MAD is noise.
- A/B must be interleaved in one session (A B A B); cross-machine numbers are not comparable.

## CI regression gates
- Use a fixed, dedicated runner class; shared CI runners cannot resolve sub-10% signals.
- Keep benchmarks out of the unit-test suite (c-unit-testing) so the fast suite stays fast.
- Store a baseline artifact (median per benchmark) from main; fail when a median moves more
  than a multiple of observed MAD (e.g. 5x MAD) — never a guessed "5% slower".
- Re-baseline deliberately, in a labeled commit, after intended changes.

## What else to measure
- `perf stat`: instructions (did codegen change?), cache-misses and branch-misses (did
  memory behavior change?); acting on them belongs to c-performance-optimization.
- Allocation counts per operation and peak RSS via `getrusage(RUSAGE_SELF)`: steadier than time.

## Why this number is wrong
- Dead code elimination: result unconsumed, so an empty loop was timed.
- First-run page faults and cold caches: no warmup, first sample 10x slow.
- Frequency ramp: sampling during boost or throttling reads drift as trend.
- Hyperthread sibling: another thread on the sibling core = unexplainable 20% loss.
- Cross-machine comparison: different microarchitecture, governor, or libc.
- Benchmarking `-O0`: you measured the compiler, not your algorithm.

## Rules
- Never benchmark `-O0` or a debug build; use the shipped optimization level.
- Never report a single timing: at least 10 repetitions, median and spread.
- Never leave results unconsumed — every benchmark has an explicit sink.
- Never compare numbers across machines or across sessions.
- Never put benchmarks in the unit-test binary or the fast CI lane.
- Never claim a win or regression smaller than the stated resolution.

## Done when
- A benchmark binary per hot module builds with release flags and exits nonzero on failure.
- Output carries median, MAD, repetition count, and the environment stamp.
- Deleting the code under test visibly changes the result.
- CI runs on a fixed runner against a stored baseline and fails past the noise threshold.
