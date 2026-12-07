---
name: cpp-debugging-and-profiling
description: Use when diagnosing C++ failures and measured performance problems. Covers GDB and LLDB workflows, core-dump analysis, symbolization and debug-info pitfalls, perf and flamegraphs, allocation profiling, record-replay techniques, post-mortem analysis of optimized builds. Not for sanitizer build and interpretation (see cpp-sanitizers-and-dynamic-analysis), benchmark gates (see cpp-benchmarking), production diagnostics (see cpp-linux-services-and-diagnostics).
---

# C++ Debugging And Profiling

## Scope
In: interactive GDB and LLDB workflows, core-dump analysis, symbolization and debug-info management, post-mortem analysis of optimized builds, record-replay with rr, perf sampling and flamegraphs, allocation profiling.
Out (see other skills): sanitizer builds and report interpretation → cpp-sanitizers-and-dynamic-analysis; fuzzing → cpp-fuzz-and-property-testing; benchmark methodology and CI gates → cpp-benchmarking; systemd and crash-report wiring → cpp-linux-services-and-diagnostics; optimization once a hotspot is proven → cpp-data-oriented-design; kernel-side tracing → out of scope for this area.

## Workflow
1. **Classify the failure** and route: crash or wrong value → debugger and core dump; slow → perf sampling; memory growth or churn → allocation profiler; intermittent or order-dependent → rr record-replay. Data races and UB detection go to cpp-sanitizers-and-dynamic-analysis first, not here.
2. **Match the binary to the artifact**: a core is only readable with the exact executable and shared libraries that produced it. Verify with `readelf -n <bin> | grep -i build` (build-id) before trusting any backtrace; mismatched binaries produce plausible, wrong stacks.
3. **Get symbols without changing the build**: keep release builds with `-g` (or separate debug files, below); never downgrade a heisenbug to `-O0` as a first move — it changes inlining and can hide the bug.
4. **Analyze the core** with the command block below; walk frames, inspect `info registers` and `info locals`, and treat `<optimized out>` per the table rather than assuming corruption.
5. **Replay when reproduction is flaky**: `rr record ./prog args` then `rr replay` gives deterministic re-execution, reverse stepping (`reverse-continue`), and watchpoints that hit at the exact write. Prefer rr over re-running a flaky crash hoping to get lucky.
6. **Profile CPU hotspots** with perf (block below) only after a benchmark or report proves a measured problem → cpp-benchmarking owns the gate; this skill explains *where* time goes.
7. **Profile allocations** when the profile is dominated by allocator or new/delete traffic: heaptrack for allocation counts, sizes, lifetimes, and leak candidates; interpret leak reports from sanitizers via cpp-sanitizers-and-dynamic-analysis.
8. **Verify**: the diagnosis names one line or condition, and either a checked-in reproducer, the archived core plus matching binaries, or a before/after profile shows the hotspot or crash is gone.

## Core-dump and post-mortem workflow
```sh
gdb ./prog /var/lib/systemd/coredump/core.prog.1000.abc.1234.6
(gdb) bt                       # crash frame first, then 'up'/'down' deliberately
(gdb) info registers ; info frame
(gdb) frame 3 ; info args ; info locals
(gdb) thread apply all bt      # always: the crashing thread is often not the culprit
(gdb) info proc mappings       # map return addresses to libraries before blaming them
```
| Symptom in an optimized build | Meaning | Action |
|---|---|---|
| `Some of the frames ... inlined` | frames collapsed by inlining | `info line`, `disassemble /s` to map pc to source |
| `value optimized out` | register-allocated or dead variable | `info scope var`, read the register, or reproduce under `-Og` |
| `??` frames in a library | missing debug info or stripped lib | install/locate the separate debug file, match build-id |
| Backtrace stops at a libc frame | corrupted stack or missing unwind info | check `.eh_frame` presence; rebuild with `-g` and frame pointers |

## Symbolization and debug info
| Situation | Recipe |
|---|---|
| Ship stripped, debug later | `objcopy --only-keep-debug prog prog.dbg && objcopy --strip-debug prog && objcopy --add-gnu-debuglink=prog.dbg prog`; GDB/LLDB find the link automatically |
| Debuginfod available (LLVM distros, Yocto) | `debuginfo-install <pkg>` or let `DEBUGINFOD_URLS` fetch symbols in gdb/lldb |
| perf stacks show `[unknown]` | rebuild hot libraries with `-fno-omit-frame-pointer`, or record with `--call-graph dwarf` |
| `-g` cost worry on release builds | `-g1` for backtraces, `-g` full for post-mortems; debug info does not change codegen |

## perf and flamegraphs
```sh
perf record -F 199 --call-graph dwarf -g -o perf.data ./prog workload
perf report --sort overhead,symbol          # text view; 'E' expands, look for allocator frames
perf script | stackcollapse-perf.pl | flamegraph.pl > flame.svg
perf stat -e cache-misses,branch-misses,instructions,cycles ./prog workload  # microarch sanity
```
- On-CPU time only: if `perf stat` shows the process is mostly idle, the problem is off-CPU (locks, I/O) → cpp-concurrency-and-coroutines for lock analysis.
- Read flamegraphs top-down for the caller chain, not by widest single frame; allocator and `memcpy` frames name a caller, not a root cause.
- Confirm every hotspot with a second run or `perf stat` before optimizing; single-run profiles lie about narrow spikes.

## Rules
- Never analyze a core dump with a binary that does not match its build-id; locate the exact artifacts first or the backtrace is fiction.
- Never conclude from one profile run; require a second run or a second tool to show the same hotspot.
- Prefer `-Og` or a `-O2 -g -fno-omit-frame-pointer` diagnostic build over `-O0`; `-O0` changes inlining, lifetime, and UB visibility and creates heisenbugs.
- Never profile a debug build and optimize what it shows; profile the shipping configuration.
- Prefer rr record-replay over repeated live runs for intermittent crashes and order-dependent bugs.
- Never use this skill for sanitizer flag selection or report semantics → cpp-sanitizers-and-dynamic-analysis owns that.
- Every diagnosis ends with an artifact: reproducer, archived core with matching binaries, or before/after profile.

## Done when
- The root cause is stated as a specific file, line, or condition, backed by a core dump, rr trace, or profile — not a hypothesis.
- For performance work: a before/after flamegraph or `perf stat` comparison shows the identified hotspot actually changed.
- For crashes: a reproducer exists in the repo, or the core file and the exact matching binary and libraries are archived together with the build-id recorded.
- Debug artifacts are reproducible: the recorded build or `objcopy` command regenerates the symbols used in the analysis.
- Any follow-up work is filed to its owner (cpp-data-oriented-design, cpp-memory-and-allocation, cpp-sanitizers-and-dynamic-analysis) rather than fixed ad hoc here.
