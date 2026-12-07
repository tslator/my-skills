---
name: cpp-fuzz-and-property-testing
description: Use when exercising C++ invariants with generated and malformed inputs. Covers RapidCheck property design, libFuzzer and AFL++ harnesses, corpus management and minimization, fuzzing in CI, sanitizer pairing, crash triage. Not for coverage measurement (see cpp-code-coverage), memory-error interpretation (see cpp-sanitizers-and-dynamic-analysis), input-validation policy (see cpp-secure-coding-and-undefined-behavior).
---

# Property-Based and Fuzz Testing

## Scope
In: choosing between property testing and coverage-guided fuzzing, RapidCheck property design, libFuzzer and AFL++ harness shape, seed corpora, corpus minimization, crash triage into regression tests, fuzzing budgets in CI.
Out (see other skills): writing the regression tests a crash becomes → cpp-unit-testing; coverage numbers and gates → cpp-code-coverage; interpreting ASan/UBSan reports a fuzz run produces → cpp-sanitizers-and-dynamic-analysis; which inputs must be rejected and why → cpp-secure-coding-and-undefined-behavior; pipeline stage layout and artifact retention → cpp-ci-cd; sanitizer build flags in the build system → cpp-compiler-linker-usage.

## Workflow
1. **Pick the technique by input shape**: structured, well-understood inputs with a testable invariant → RapidCheck; a function that consumes untrusted bytes (parser, deserializer, decompressor, decoder) → libFuzzer or AFL++. If both apply, run RapidCheck in the unit suite and a byte-level fuzzer continuously.
2. **Pick the fuzz target**: the outermost function that accepts raw bytes before any hand-written validation strips them. Fuzzing a function whose input is already a validated struct finds almost nothing; move the target closer to the wire.
3. **Make the target deterministic**: no wall clock, no unseeded randomness, no network, no filesystem outside a temp directory. Non-deterministic harnesses produce unreproducible crashes; fake the clock instead → cpp-unit-testing.
4. **Write the harness** from the shapes below. One logical call per input; never loop internally (it starves the fuzzer's feedback); swallow no exception the caller could legitimately see unless the contract says the function never throws.
5. **Build with a sanitizer always on**: libFuzzer with `-fsanitize=fuzzer,address` (add `,undefined` when triaging logic UB). Never ship a fuzz configuration without at least ASan; a fuzzer without a sanitizer sees only crashes, not memory errors → cpp-sanitizers-and-dynamic-analysis.
6. **Seed the corpus**: hand-write 5–20 valid inputs covering each grammar branch, checked into `fuzz/seed_corpus/`. Empty seeds waste the first hours of every campaign.
7. **Run and minimize**: campaign per the budgets table; then shrink the found corpus with `-merge=1` (libFuzzer) or `afl-cmin`, and shrink each crasher with `afl-tmin` or libFuzzer's `-minimize_crash=1`.
8. **Triage every crash**: dedupe by top-of-stack signature, minimize, reproduce with the single input file, then write a failing unit test that embeds the minimized input → cpp-unit-testing. A crash without a regression test is not fixed.
9. **Place in CI**: a bounded smoke fuzz (30–60 s per target) on pull requests; longer campaigns on main or nightly with the minimized corpus uploaded as an artifact → cpp-ci-cd.

## Technique selection
| Situation | Tool | Why |
|---|---|---|
| Invariant over structured values (round-trip, sort idempotence, model comparison) | RapidCheck | generates typed values, shrinks to a minimal counterexample, runs inside the unit suite |
| Byte parser / deserializer / decompressor | libFuzzer | in-process, coverage-guided, sanitizer pairing built in, fastest iteration on x86-64 Linux |
| Same target on a project already using AFL++ tooling, or formats needing schedule/queue features | AFL++ (persistent mode) | fork server isolates crashes, `afl-cmin`/`afl-tmin` are excellent, works with gcc |
| Property holds only for valid inputs | RapidCheck with filtered generators (`RCPRE`) or a structure-aware libFuzzer harness | rejecting 99.9% of raw bytes wastes the fuzzer |

## Harness shapes
```cpp
// fuzz/parse_fuzz_target.cpp — libFuzzer: one call, deterministic, sanitizer build
extern "C" int LLVMFuzzerTestOneInput(const uint8_t *data, size_t size) {
  Parser p;
  auto doc = p.parse({data, size});   // must not crash on any input
  if (doc) doc->validate();           // exercise downstream invariants too
  return 0;                           // no loops, no global mutable state
}
```
```cpp
// AFL++ persistent mode: reset state per iteration, never fork per input
extern "C" int LLVMFuzzerRunDriver(int *argc, char ***argv, int (*)(const uint8_t *, size_t));
int main(int argc, char **argv) {
  return LLVMFuzzerRunDriver(&argc, &argv, LLVMFuzzerTestOneInput); // AFL++ 4.0+ shim
}
```
```cpp
// RapidCheck: name the invariant, shrink is automatic
RC_CHECK("parse(serialize(x)) == x",
  rc::check("roundtrip", [](const Doc &d) {
    auto bytes = serialize(d);
    auto back  = parse(bytes);
    return back.has_value() && *back == d;
  }));
```

## Corpus, minimization, and budgets
```sh
# libFuzzer: run, then minimize the corpus to a coverage-equivalent set
./parse_fuzz -rss_limit_mb=2048 -max_total_time=3600 fuzz/corpus fuzz/seed_corpus
./parse_fuzz -merge=1 fuzz/corpus_min fuzz/corpus fuzz/seed_corpus
# AFL++ equivalents
afl-cmin -i fuzz/corpus -o fuzz/corpus_min -- ./parse_afl @@
afl-tmin -i fuzz/crashes/id:000000 -o fuzz/crashes/min_0 -- ./parse_afl @@
```
| Campaign | Budget | Rationale |
|---|---|---|
| PR smoke fuzz | 30–60 s per target | catches only regressions introduced by the diff; must not slow the pipeline |
| Nightly on main | 1–6 h per target | diminishing returns after ~6 h without new seeds |
| New target first week | 24 h+ with continuous corpus retention | the corpus is the asset; commit the minimized result back to the repo |

## Rules
- Never run a fuzz target without ASan (or HWASan on AArch64); never fuzz with only UBSan, it misses memory errors.
- Never loop inside a libFuzzer harness; one logical call per input keeps coverage feedback sharp.
- Never commit raw crashers or the working corpus; commit only minimized crash inputs and the `-merge=1`/`afl-cmin` result.
- Never close a crash without a minimized reproducer file and a passing-after-fix unit test.
- Prefer RapidCheck for invariants expressible over generated typed values; prefer byte fuzzers wherever untrusted bytes enter the process.
- Never let the harness depend on time, locale, or unseeded randomness; every crash file must replay deterministically.
- Keep RapidCheck properties in the normal test suite with a fixed seed set; keep long campaigns out of PR CI.

## Done when
- Every function that accepts untrusted input has a named fuzz target that builds with `-fsanitize=fuzzer,address` and runs ≥ 60 s with zero reports.
- `fuzz/seed_corpus/` is checked in and non-empty for every target; the minimized working corpus is committed or archived by CI.
- Each historical crash has a minimized input file and a unit test that fails without the fix.
- CI runs a bounded smoke fuzz per PR and a longer nightly campaign, with corpora and crashers retained as artifacts.
- Every RapidCheck property states its invariant in its name and runs in the standard test target.
