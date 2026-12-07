---
name: cpp-sanitizers-and-dynamic-analysis
description: Use when detecting memory errors, undefined behavior, and data races in C++ builds. Covers ASan, UBSan, TSan, and MSan selection and pairing, build flag requirements, suppression policy, Valgrind where sanitizers do not reach, report interpretation, CI placement. Not for compiler warning policy (see cpp-compiler-linker-usage), fuzzing (see cpp-fuzz-and-property-testing), interactive debugging (see cpp-debugging-and-profiling).
---

# Sanitizers and Dynamic Analysis

## Scope
In: choosing ASan, UBSan, TSan, or MSan for a bug class, legal sanitizer combinations and their build requirements, making reports fail builds, suppression discipline, reading a sanitizer report, deciding when Valgrind still earns its runtime cost, CI job placement.
Out (see other skills): which warning and optimization flags the default build carries → cpp-compiler-linker-usage; driving sanitizers with generated inputs → cpp-fuzz-and-property-testing; GDB, core dumps, and post-mortem work → cpp-debugging-and-profiling; pipeline stage layout and caching → cpp-ci-cd; designing race-free code once TSan names the race → cpp-concurrency-and-coroutines.

## Workflow
1. **Map the bug class to a sanitizer** with the selection table. If the question is "is there any memory error anywhere", the default answer is ASan plus UBSan together; do not deliberate further.
2. **Respect pairing constraints**: ASan + UBSan is the standard combined build. TSan never shares a binary with ASan or MSan. MSan requires every linked object (except libc) to be instrumented — if any dependency is prebuilt, drop MSan and use Valgrind memcheck instead.
3. **Build one configuration per sanitizer family** (`build-asan/`, `build-tsan/`): always `-g -fno-omit-frame-pointer -O1` (never `-O0` for UBSan — dead code elimination differences hide bugs; never `-O2` with ASan line numbers you can trust less). Add `-fno-sanitize-recover=all` to UBSan so UB aborts with a non-zero exit.
4. **Force failures from reports**: set `ASAN_OPTIONS=halt_on_error=1:detect_leaks=1`, `UBSAN_OPTIONS=halt_on_error=1`, `TSAN_OPTIONS=halt_on_error=1`; a sanitizer run that exits 0 despite printing a report is a broken gate.
5. **Run the full test suite**, not a smoke subset; leak detection on Linux runs with ASan, so the ASan job doubles as the leak gate.
6. **Interpret each report to an owner**: ASan prints allocation, deallocation, and error stacks — the bug is the pairing of two of them, not the last one; UBSan prints file:line plus the exact UB, fix at the printed line, not at the call site that fed it; TSan names both racing accesses and one holding stack.
7. **Apply suppression discipline**: suppressions only for third-party or vendored code, one line per entry with the library and version, stored in the repo (`sanitizer.supp`), reviewed quarterly. Never suppress first-party code; fix it or file a tracked issue.
8. **Reach for Valgrind only where sanitizers cannot** (niche table below); its 2–20× slowdown and single-process model make it the fallback, not the default.
9. **Place in CI**: ASan + UBSan on the full suite as a required PR job; TSan as a required job only for targets with threads, otherwise nightly; MSan or Valgrind nightly. Report artifacts on failure → cpp-ci-cd.
10. **Verify**: inject a deliberate use-after-free on a branch; the ASan job must fail with a symbolized report naming the file and line.

## Sanitizer selection and constraints
| Bug class | Sanitizer | Hard constraints |
|---|---|---|
| Heap/stack/global overflow, use-after-free, double free, leaks (Linux) | ASan | clang or gcc ≥ 4.8; ~2× memory, 73% typical slowdown; needs `-g -fno-omit-frame-pointer` for usable stacks |
| Signed overflow, misaligned access, null deref, out-of-range enum, integer division UB, missing virtual override | UBSan | pair with `-fno-sanitize-recover=all`; `-fsanitize=undefined` excludes implicit-conversion checks — add `implicit-conversion` only as a separate cleanup campaign |
| Data races, lock-order inversions | TSan | clang or gcc; cannot coexist with ASan/MSan; instrumented threads only — races against uninstrumented threads are invisible |
| Reads of uninitialized memory | MSan | clang only; every non-libc object must be instrumented or results are garbage; no leak detection |
| Same as ASan on AArch64 / Android / Fuchsia | HWASan | MTE-tagged, weaker precision than ASan, different report format |

## Build and run reference
```sh
# ASan + UBSan (the default pair)
cmake -S . -B build-asan -DCMAKE_BUILD_TYPE=Debug \
  -DCMAKE_CXX_FLAGS="-O1 -g -fno-omit-frame-pointer -fsanitize=address,undefined -fno-sanitize-recover=all"
ctest --test-dir build-asan --output-on-failure
ASAN_OPTIONS=halt_on_error=1:detect_leaks=1:suppressions=sanitizer.supp ./app

# TSan (separate directory, never with ASan)
cmake -S . -B build-tsan -DCMAKE_CXX_FLAGS="-O1 -g -fno-omit-frame-pointer -fsanitize=thread"
TSAN_OPTIONS=halt_on_error=1:second_deadlock_stack=1 ctest --test-dir build-tsan
```
```
# sanitizer.supp — third-party only, one reason per line
leak:libcurl            # vendored 8.9.0, allocates arena at init, fixed upstream in 8.12
runtime_error:libxml2   # throws across C boundary in SAX setup, known upstream
```

## Valgrind's remaining niche
| Situation | Tool | Why sanitizers do not reach |
|---|---|---|
| Binary cannot be rebuilt (shipped vendor binary) | memcheck | sanitizers are compile-time |
| MSan impossible because dependencies are prebuilt | memcheck | catches uninit reads with no rebuild of your deps |
| Heap profiling / fragmentation over time | massif, heaptrack | ASan reports errors, not allocation history |
| Instruction-level hotspots for correctness puzzles | callgrind | cache-simulation profiling |
| One-off race check on a gcc build without TSan support | drd | weaker than TSan, but needs no relink |

## Rules
- Never ship or QA-test a sanitizer binary; sanitizers are diagnostic configurations, not release variants.
- Never combine TSan with ASan or MSan in one binary; never combine MSan with uninstrumented first-party objects.
- Never accept a sanitizer report as "fixed" without the report disappearing from a rerun of the exact failing command.
- Never suppress first-party findings; suppressions name a third-party library and carry a reason, and the file is reviewed on every dependency bump.
- Always build with `-g -fno-omit-frame-pointer`; an unsymbolized ASan stack is a tooling failure, not a result.
- Prefer the ASan + UBSan pair on the full test suite in every PR over any single exotic sanitizer in a nightly.
- Never treat "ASan clean" as "memory safe": leaks need Linux ASan or Valgrind, and uninit reads need MSan or memcheck.

## Done when
- CI has a required ASan + UBSan job running the full suite with `halt_on_error` and `-fno-sanitize-recover=all`, and a deliberate use-after-free makes it fail with a symbolized report.
- Every threaded target has a TSan job; no build directory mixes TSan with ASan or MSan.
- `sanitizer.supp` exists, every entry names a third-party library with a reason, and no entry matches first-party paths.
- Open sanitizer findings are each fixed or tracked, and no report has been silenced by an option such as `detect_leaks=0` in CI.
- Valgrind usage is limited to the niche table and runs nightly, not on every PR.
