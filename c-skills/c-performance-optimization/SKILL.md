---
name: c-performance-optimization
description: Use when profiling and improving speed or memory use of C code. Covers measurement methodology, compiler optimization levels and their assumptions, cache and layout effects, branch prediction, vectorization hints, algorithmic fixes, allocation reduction. Not for building a benchmark harness (see c-benchmarking), OS-level tracing (see c-performance-tracing), size limits on MCUs (see c-memory-constrained-programming).
---

# Performance Optimization

## Scope
In: finding and fixing the hot path in C code — algorithmic, memory-traffic, layout,
vectorization, branch, and allocation work — with before/after numbers on a fixed workload.
Out (see other skills): harness design and CI regression gates → c-benchmarking, tracing a
live process with perf or strace → c-performance-tracing, MCU flash and RAM budgets →
c-memory-constrained-programming, fast-math semantics → c-numeric-and-floating-point, flag
wiring in the build → c-compiler-linker-usage, container choice → c-data-structures,
allocation ownership → c-pointers-and-memory.

## Workflow
1. **Fix the workload before the code**: name the input that represents real use (size, key
   distribution, thread count). Optimizing against an unrepresentative input is wasted work.
2. **Build one harness and freeze it** (see c-benchmarking): same flags, same machine, CPU
   pinned with `taskset -c 2`, turbo off if you cannot pin, keep the baseline binary.
3. **Measure before touching anything**: `perf stat ./prog` gives time, instructions, IPC,
   cache misses, and branch misses in one block; add peak RSS from `/usr/bin/time -v`.
4. **Attack in order of payoff**: algorithm and data structure → memory traffic and layout →
   compiler options → vectorization → branch layout → micro-tuning. Each step down has a
   lower ceiling and more UB risk.
5. **One change per commit, then re-measure.** If the delta is inside run-to-run noise,
   revert it — clever code that does not pay is a net loss in review and portability.
6. **Record the numbers in the commit message**: `12.4 ms → 8.1 ms (-35%), 4.1e9 → 2.6e9
   insns, cache-misses 3.2% → 0.9%`, plus workload name and machine.

## Order of payoff
| Layer | Typical win | Check |
|---|---|---|
| Complexity class (hash a lookup, drop a nested scan) | 10x–1000x | operation count vs. input size |
| Traversal order and layout (index instead of pointer chase, row-major inner loop) | 2x–10x | cache-misses, IPC |
| Allocation and syscall batching | 1.5x–5x | malloc count, `strace -c` |
| `-flto`, `-O3`, `restrict` (vectorization) | 1.1x–2x | vectorizer diagnostics |
| Branch layout, prefetch, intrinsics | 1.0x–1.3x | branch-misses, A/B per change |

## Compiler levels and their assumptions
- `-O2` is the release baseline; never benchmark `-O0` or `-O1`. `-O3` adds vectorization
  and unrolling — measure it, code growth can cost I-cache in large functions.
- `-flto` (pass at compile **and** link) is often the cheapest real win when the code is
  many small functions across translation units; it also exposes latent ODR errors.
- `-march=` only for a target you actually deploy to; `-march=native` never ships.
- Mark non-overlapping pointer parameters `restrict`; without it the compiler must assume
  aliasing and will not vectorize or hoist loads.
- Every optimization assumes defined behavior: strict aliasing, signed overflow, unaligned
  access. If `-O2` "breaks" the code, the code was already wrong →
  c-undefined-behavior-and-portability. `-fno-strict-aliasing` is a bisect probe for a
  type-punning bug, not a tuning knob; fix the bug with `memcpy`.

## Memory traffic and layout
- Fewer allocations beats faster allocations: one arena per request or buffer, reused and
  freed in bulk, instead of one `malloc` per item.
- Avoid copies: pass `ptr, len` instead of duplicating. Batch syscalls too: `writev` for
  scattered buffers, a buffered stream instead of one `write` per record.
- Layout decision: array of structs when you touch all fields of one item; struct of arrays
  when a loop streams one field across many items (that is what makes it vectorizable).
- Traverse in the order the data is stored. For nested loops the innermost loop must walk
  contiguous memory; swap loop order or transpose once rather than stride.
- Shared counters on one cache line serialize threads. Pad each counter to 64 B or give
  each thread its own shard and sum at the end (see c-concurrency-and-atomics).

## Vectorization
- Ask the compiler, do not guess: GCC `-fopt-info-vec-optimized -fopt-info-vec-missed`;
  Clang `-Rpass=loop-vectorize -Rpass-missed=loop-vectorize`.
- Common blockers: possible aliasing (add `restrict`), a function call in the body (make it
  inlineable or use `-flto`), strided or gather access, unpredictable inner branch, and float
  reductions the compiler may not reassociate without fast-math semantics.
- Prefer restructuring the loop over intrinsics: reach for intrinsics only where the
  diagnostic says the loop cannot be vectorized and the loop is proven hot.

## Branches and cache
- Use `__builtin_expect`/`[[unlikely]]` only for skew you know from data; it places code, it
  does not predict. Partitioning or sorting data so the branch becomes consistent usually
  wins over a branchless rewrite.
- Branchless masks and `cmov` help only when mispredicts dominate: compare `branch-misses`
  before and after, and keep the branchy version if it is within noise.
- Cache lines are 64 B on x86 and ARM64: keep hot fields adjacent, move cold or rarely read
  fields to a side array so a scan touches fewer lines.
- Software prefetch only when the next address is known at least one iteration ahead and the
  loop is memory-bound; in L1-resident loops it usually costs throughput.

## Symptom, likely cause, how to confirm
| Symptom | Likely cause | How to confirm |
|---|---|---|
| Time grows faster than input size | nested scan, hash collisions, repeated search | count operations with a counter; `perf record` hot symbol |
| High cycles, IPC below 1 | cache misses, pointer chasing | `perf stat` cache-misses and IPC; check traversal order |
| No change from `-O2` to `-O3` | loop not vectorized | `-fopt-info-vec-missed` / `-Rpass-missed=loop-vectorize` |
| Scaling stops past 2 threads | false sharing on a shared counter | pad to 64 B and re-measure; `perf c2c` |
| Faster at `-O1` than `-O2` | UB the optimizer exploits | rebuild with sanitizers; `-fno-strict-aliasing` as a probe only |
| CPU idle, time tracks record count | one syscall per record | `strace -c` syscall counts → c-performance-tracing |
| Allocator in the profile | per-item `malloc` | count allocations, arena-allocate, re-measure |

## Rules
- Never claim a speedup without before/after numbers from the same harness, flags, and
  machine, over at least three runs.
- Never use `-ffast-math`, `-fno-strict-aliasing`, or `-march=native` as a performance fix;
  each changes semantics or portability (see c-numeric-and-floating-point,
  c-undefined-behavior-and-portability).
- Never hand-write intrinsics before the vectorizer diagnostics say the loop cannot be
  vectorized.
- Never optimize a path you have not profiled in this project; folklore is not a measurement.
- Never trade defined behavior or correctness for speed without a written note and a test.
- Revert any change that lands inside noise, including "while I was here" rewrites.

## Done when
- Workload, machine, flags, and baseline binary are recorded, and the baseline reproduces
  its number.
- Every retained change has a measured delta larger than run-to-run noise, written in its
  commit message.
- No change remains that was kept as an optimization without a number.
- Remaining hot spots are listed with their profile share so the next session can resume.
