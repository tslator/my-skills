---
name: cpp-benchmarking
description: Use when measuring C++ performance and guarding against regressions. Covers microbenchmark methodology and pitfalls, Google Benchmark and nanobench, allocation and latency measurement, representative workloads, regression gates in CI, profiler-guided follow-up. Not for optimization techniques (see cpp-data-oriented-design), coverage gates (see cpp-code-coverage), production diagnostics (see cpp-linux-services-and-diagnostics).
---

# C++ Benchmarking

## Scope
In: microbenchmark methodology, Google Benchmark and nanobench harnesses, optimizer and cache pitfalls, throughput versus latency versus allocation measurement, statistical regression gates in CI, handoff from a measured hotspot to a profiler.
Out (see other skills): optimization techniques once a hotspot is known → cpp-data-oriented-design; allocator and pool implementation → cpp-memory-and-allocation; container choice inside existing layouts → cpp-containers-and-algorithms; pipeline structure for the gate job → cpp-ci-cd; optimization levels and LTO flags of the shipping build → cpp-compiler-linker-usage; production and on-call diagnostics → out of scope for this area.

## Workflow
1. **Fix the question before coding**: decide whether the metric is throughput (items/sec), latency (per-op time), or allocations/op. A benchmark that reports all three answers none of them; write one benchmark per question.
2. **Pick the harness**:
   - Google Benchmark is the default: repetitions, statistics, JSON output, and comparison tooling are built in.
   - Choose nanobench when the project cannot take a build dependency on Google Benchmark or needs a single-header harness in a benchmark-only target.
   - Never hand-roll timing loops; they re-introduce every pitfall below.
3. **Write the benchmark against the shipping configuration**: same `-O` level, same LTO setting, same allocator as production. A `-O0` benchmark measures a program that does not exist.
4. **Consume every result**: pass computed values to `benchmark::DoNotOptimize` (or `benchmark::ClobberMemory` when stores must land). If the optimizer can prove the result unused, it deletes the work and you measure an empty loop.
5. **Exclude setup from timing**: allocate and seed inputs before the `for (auto _ : state)` loop; use `state.PauseTiming()`/`ResumeTiming()` only when setup must happen per iteration.
6. **Control the environment**: pin to an isolated core, set the CPU governor to performance, disable turbo/boost if the platform allows, and keep the A/B binaries in the same run so drift affects both. Cross-machine numbers are not comparable.
7. **Run with repetitions**: `--benchmark_repetitions=20 --benchmark_report_aggregates_only=true` and report median and spread, never a single mean.
8. **Gate on statistics, not vibes**: store a baseline JSON per machine class and compare with `gbench compare <baseline.json> <new.json>`; reject a change when the median shift exceeds `max(2%, 3 × baseline stddev)`. A delta inside noise is "no change", not "faster".
9. **Escalate unexplained hotspots**: when a benchmark regresses and the diff does not explain it, hand the binary to sampling and allocation profiling → cpp-debugging-and-profiling; do not guess-optimize.
10. **Verify**: rerun the full suite twice on the same machine; every benchmark's median moves less than the gate threshold between the two runs, proving the harness itself is stable.

## Harness selection
| Situation | Harness | Why |
|---|---|---|
| Default for a CMake project | Google Benchmark | repetitions, aggregates, JSON, `gbench` comparison tooling |
| Header-only constraint or benchmark-only target | nanobench | single header, good outlier handling, no link dependency |
| One-off question during design | none yet | answer it with a profiler run → cpp-debugging-and-profiling instead |

## Optimizer and measurement pitfalls
```cpp
static void BM_Parse(benchmark::State& state) {
  const std::string input = MakeRepresentativeInput(state.range(0)); // setup, untimed
  for (auto _ : state) {
    auto result = Parse(input);                    // work under test
    benchmark::DoNotOptimize(result);              // keeps result live; may stay in a register
  }
  benchmark::ClobberMemory();                      // forces pending stores to memory
}
BENCHMARK(BM_Parse)->Arg(64)->Arg(4096)->Arg(1 << 20)
  ->Iterations(10)->Repetitions(20)->ReportAggregatesOnly(true);
```
- `DoNotOptimize` alone can let stores be hoisted out of the loop; call `ClobberMemory()` after loops that write memory.
- Varying input sizes via `state.range(0)` exposes cache-cliff behavior; a single size hides it.
- Watch for loop-invariant hoisting: if the compiler can compute the answer once, add an input that changes per iteration.
- Latency questions need per-op timing with `state.SetItemsProcessed`; throughput questions need `state.SetBytesProcessed`.

## Regression gate
| Rule | Value | Rationale |
|---|---|---|
| Baseline | `main` (or release branch) rebuilt on the same machine class | cross-machine drift dwarfs most real regressions |
| Noise floor | measure once per week; store per-benchmark stddev | gates must exceed the harness's own noise |
| Reject threshold | median shift > max(2%, 3 × baseline stddev) | catches real regressions, ignores scheduler jitter |
| Allocation gate | new/delete count per op must not increase | allocator noise hides in time; counts do not |
| Reruns on failure | one rerun allowed, then block | hides nothing that a second run does not |

## Rules
- Never benchmark a debug or `-O0` build; the configuration must match the shipping binary's optimization and LTO settings.
- Never trust a single run or a single iteration; every reported number carries repetitions and a spread.
- Never let a computed result die unused; every benchmark ends with `DoNotOptimize`/`ClobberMemory` or an observable side effect.
- Never compare numbers across machines, kernel governors, or benchmark binaries built differently; A/B belongs in one process run.
- Prefer relative deltas against a stored baseline over absolute wall-clock claims.
- Never gate CI on wall-clock time without a measured noise floor for that runner.
- Never optimize inside this skill; once the hotspot is proven, techniques come from cpp-data-oriented-design.

## Done when
- A dedicated benchmark target builds and runs, and its output includes repetitions with median and spread for every benchmark.
- Every benchmark consumes its result (`DoNotOptimize`/`ClobberMemory` present or side effect observable).
- A baseline JSON is stored, and the exact `gbench compare` (or equivalent) command with its threshold is recorded in the repo.
- The CI gate job runs benchmarks on a fixed machine class and fails on deltas above the stated threshold, including allocation-count increases.
- Two consecutive full runs on one machine agree within the gate threshold, proving harness stability.
