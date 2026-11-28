---
name: c-sanitizers-and-runtime-checks
description: Use when building with runtime error detectors. Covers ASan, UBSan, TSan, and MSan selection and incompatibilities, build flags and symbolization, suppression files, Valgrind use when sanitizers are unavailable, reading reports and minimizing reproducers. Not for the language rules behind the findings (see c-undefined-behavior-and-portability), fuzz harnesses (see c-fuzz-testing), hardening for production (see c-binary-hardening).
---

# Sanitizers and Runtime Checks

## Scope
In: choosing a runtime detector for a bug class, the build flags it needs, runtime options and suppressions, decoding reports, shrinking a reproducer.
Out (see other skills): the language rule a finding violates → c-undefined-behavior-and-portability, fuzz harnesses → c-fuzz-testing, exploit mitigations shipped to users → c-binary-hardening, interactive post-mortem → c-debugging, where flags belong in the build → c-compiler-linker-usage, CI job wiring → c-ci-cd, kernel KCSAN and KASAN → c-kernel-synchronization and c-kernel-debugging-tracing, MSVC runtime checks → c-windows-msvc-portability.

## Workflow
1. **Name the bug class before choosing the tool** — a wrong guess costs a full rebuild. Memory error or leak → ASan, uninitialised read → MSan, race → TSan, language-rule violation → UBSan.
2. **Build a dedicated sanitizer configuration in its own build directory.** `-fsanitize=` must appear on every compile **and** link line, including each shared library, or the runtime is not linked. Never reuse a release or coverage build.
3. **Add `-g -fno-omit-frame-pointer` to every sanitizer build.** Without frame pointers the unwinder falls back to stack scanning and reports show raw addresses, not functions. Use `-O1` so behaviour stays close to what ships.
4. **Make findings fatal**: `-fno-sanitize-recover=all` for UBSan, plus the option keys below, so the run exits nonzero on the first finding instead of printing and continuing.
5. **Run the existing suite** (c-unit-testing) under the sanitizer before writing new tests — it is the cheapest full-code coverage available.
6. **Triage the first report only.** State is corrupt after the first ASan error, so later reports in the same run are noise.
7. **Minimize the reproducer**: shrink the input first, then the code, until one file and one call reproduce it; keep it as a regression test and a fuzz seed (c-fuzz-testing).
8. **Verify**: inject a deliberate one-byte overflow and confirm the build reports it. A silent sanitizer is worse than none.

## Detector selection
| Bug class | Detector | Build flag | Cost |
|---|---|---|---|
| Heap/stack/global overflow, use-after-free, double free | ASan | `-fsanitize=address` | ~2x time, 2-3x memory |
| Leaks still reachable at exit | LSan (inside ASan, Linux only) | `-fsanitize=address`, `detect_leaks=1` | small |
| Uninitialised reads | MSan (Clang only) | `-fsanitize=memory -fsanitize-memory-track-origins=2` | ~3x time |
| Data races | TSan | `-fsanitize=thread` | 5-15x time, 5-10x memory |
| Signed overflow, null deref, misaligned access, bad casts | UBSan | `-fsanitize=undefined,alignment,integer` | ~1.1x |
| Any of the above without sanitizer support | Valgrind memcheck / helgrind | none — run under `valgrind` | 20-50x |

`-fsanitize=undefined` excludes `alignment` and `integer` (implicit truncation, sign change) — name them. GCC has no MSan and no `integer`: use `-fsanitize=undefined,bounds,alignment,signed-integer-overflow`.

## Combining detectors
| Pair | Verdict | Rule |
|---|---|---|
| ASan + UBSan | yes | one build: `-fsanitize=address,undefined` |
| ASan + TSan | never | separate builds — TSan owns its own runtime and shadow mapping |
| ASan + MSan | never | both replace the allocator and claim the shadow memory |
| TSan + any other sanitizer | never | TSan must be the only sanitizer in the binary |
| MSan + uninstrumented dependency | never | rebuild everything with `-fsanitize=memory` or it reports false uninitialised reads |
| ASan + Valgrind | never | one detector per run |
| ASan + jemalloc/tcmalloc | avoid | drop the allocator; if impossible ASan goes first in `LD_PRELOAD` |
| ASan + closed-source blob | partial | interceptors still catch heap misuse; redzone checks inside the blob are lost |

## Build and run
```bash
# Flags go on compile AND link; keep this build separate from release and coverage.
export CFLAGS="-O1 -g -fno-omit-frame-pointer -fsanitize=address,undefined -fno-sanitize-recover=all"
cmake -S . -B build-asan -DCMAKE_C_FLAGS="$CFLAGS" -DCMAKE_EXE_LINKER_FLAGS="$CFLAGS" && cmake --build build-asan -j
ASAN_OPTIONS=detect_leaks=1:halt_on_error=1:print_stacktrace=1:log_path=/tmp/asan ctest --test-dir build-asan --output-on-failure
```
`log_path` writes one `asan.<pid>` file per process; with parallel tests it is the only way to keep reports readable.

## Runtime options
| Variable | Keys worth knowing | Notes |
|---|---|---|
| `ASAN_OPTIONS` | `detect_leaks`, `halt_on_error`, `abort_on_error`, `print_stacktrace`, `log_path`, `exitcode`, `detect_stack_use_after_return`, `verbosity` | `abort_on_error=1` yields a core dump for c-debugging; `detect_stack_use_after_return=1` is Clang's default and opt-in under GCC; `verbosity=1` proves the runtime loaded |
| `UBSAN_OPTIONS` | `halt_on_error`, `print_stacktrace`, `log_path` | without `print_stacktrace` you get a file and line with no stack |
| `TSAN_OPTIONS` | `halt_on_error`, `history_size`, `second_deadlock_stack`, `log_path`, `suppressions` | `history_size=7` gives the second access stack that makes a race actionable |
| `LSAN_OPTIONS` | `suppressions`, `max_leaks`, `report_objects` | `max_leaks=0` prints every leak, not the top few |

Keys inside one variable are separated with `:`.

## Suppressions
```
# leak.supp — LSan matches the allocating function, not the symptom
leak:CRYPTO_malloc
leak:g_malloc
```
Pass it as `LSAN_OPTIONS=suppressions=$PWD/leak.supp`; ASan and TSan take the same `suppressions=` key with their own syntax, Valgrind uses `--suppressions=vg.supp` and `--gen-suppressions=all` to emit entries.
Legitimate: third-party allocation caches (OpenSSL, GLib, fontconfig, arena allocators) that free at unload, and documented one-shot globals. A lie: a line naming your own function, a suppressed race, or an entry copied from a report you did not read. Every line needs a comment naming the library and the reason.

## Valgrind fallback
Reach for Valgrind when sanitizers are not an option: GCC has no MSan, Windows has no TSan, a closed-source blob cannot be rebuilt, or the toolchain is old.
```bash
valgrind --tool=memcheck --leak-check=full --show-leak-kinds=definite,possible \
  --errors-for-leak-kinds=definite --track-origins=yes --num-callers=40 --error-exitcode=9 ./prog
```
Build with `-g -O0 -fno-omit-frame-pointer` and no `-fsanitize=` flags. `helgrind` finds races without a runtime but floods with false positives; `drace` is unmaintained — use TSan instead. `--vgdb=yes` hands a hung process to a debugger.

## Reading a report
- `ERROR: AddressSanitizer: heap-buffer-overflow on address 0x...` then `READ of size 8 ... thread T0`: the direction and size separate an off-by-one from a whole-struct copy.
- `0x... is located 0 bytes to the right of 64-byte region` — that offset is the bug. Zero means index `size`, a positive offset means a bad length or stride.
- The faulting stack comes first, then `allocated by thread T0 here` and, for a use-after-free, `freed by thread T0 here`. The alloc/free pair identifies the ownership error; the fault only names the victim.
- Shadow legend: `fd` freed heap region, `fa`/`fc` heap redzone, `f1`/`f3` stack redzone, `f8` stack use after scope, `f5` stack after return, `00` addressable. The shadow byte is `address >> 3` on x86_64.
- `stack-use-after-return` is a real bug even when release builds tolerate it (see c-undefined-behavior-and-portability).

## Rules
- Never ship, benchmark, or profile a sanitizer build; it is a test artifact (production flags → c-binary-hardening).
- Never combine incompatible sanitizers to save a rebuild — build twice.
- Never triage a report with unsymbolized frames: fix `-g -fno-omit-frame-pointer` or `llvm-symbolizer` first.
- Never suppress a finding you have not minimized, and never suppress a race.
- Never leave `halt_on_error=0` in CI; only the first finding is trustworthy.
- Never mix coverage instrumentation into the sanitizer binary whose gate you report (see c-code-coverage).

## Done when
- A sanitizer build directory exists and `ninja -t commands` (or `make -n`) shows `-fsanitize=` on every compile and link line.
- The suite runs under it, exits nonzero on an injected one-byte overflow, and is clean afterwards.
- Every suppression line names a third-party allocator and a reason.
- Each fixed finding has a minimized regression test that fails without the fix.
