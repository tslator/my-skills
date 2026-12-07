---
name: cpp-code-coverage
description: Use when measuring and acting on C++ test coverage. Covers gcov and llvm-cov setup, line versus branch versus region coverage, exclusion and suppression policy, coverage-guided gap finding, CI gates and trends, regression suite maintenance. Not for writing the tests themselves (see cpp-unit-testing), fuzz harnesses (see cpp-fuzz-and-property-testing), pipeline layout (see cpp-ci-cd).
---

# C++ Test Coverage

## Scope
In: choosing gcov versus llvm-cov instrumentation, the dedicated coverage build, metric selection (line, function, branch, region), report generation, exclusion and suppression policy, turning uncovered regions into test gaps, CI thresholds and trend tracking, regression-suite upkeep.
Out (see other skills): authoring the tests that close a gap → cpp-unit-testing; fuzzing to reach hard inputs → cpp-fuzz-and-property-testing; pipeline stage structure, caching, artifact hosting → cpp-ci-cd; general compiler flag policy and optimization levels → cpp-compiler-linker-usage; sanitizer build matrices → cpp-sanitizers-and-dynamic-analysis.

## Workflow
1. **Match instrumentation to the compiler**: Clang build → llvm-cov (`-fprofile-instr-generate -fcoverage-mapping`); GCC build → gcov (`--coverage`). Never mix (GCC `.gcda` cannot feed `llvm-cov`); if the project builds with both compilers, pick one as the coverage compiler and gate only on it.
2. **Create a dedicated coverage configuration** (`build-cov/`): `-O0 -g` for gcov, `-O0 -g` or `-O1 -g` for llvm-cov, never `-O2` (inlining and constant folding erase branches before instrumentation sees them). Keep it separate from sanitizer and release directories.
3. **Run the full test suite** in that configuration so every test binary emits data; a gate built on the unit suite alone understates integration reach.
4. **Generate the report** with the commands below; llvm-cov for C++ because it understands regions, templates, and `inline` functions that gcov double-counts across translation units.
5. **Choose metrics by purpose**: line coverage for the gate, branch and region coverage for finding gaps. Never gate on branch coverage repo-wide — template and exception-path branches make it permanently noisy.
6. **Apply the exclusion policy** below before judging any number; measure again after exclusions so the baseline reflects code a human could test.
7. **Turn gaps into work**: list uncovered branches in recently changed files, hand each to cpp-unit-testing as a named missing case → cpp-unit-testing; inputs no unit test can construct go to cpp-fuzz-and-property-testing.
8. **Gate on the diff, trend the total**: CI fails when changed lines fall below the diff threshold; publish total coverage each run and alert on a downward trend rather than ratcheting the global number blindly.
9. **Verify**: one documented command regenerates the report from a fresh clone, the threshold check exits non-zero on an artificially uncovered line, and exclusions match the policy list.

## Instrumentation and reports
| Compiler | Instrument | Report tool | C++ quality |
|---|---|---|---|
| Clang | `-fprofile-instr-generate -fcoverage-mapping` | `llvm-cov report / show / export` | regions (short-circuit, ternary), function templates, header dedup |
| GCC | `--coverage` (`-fprofile-arcs -ftest-coverage`) | `gcovr` or `lcov` + `genhtml` | line + branch; templates inflate per-TU counts, needs `--exclude-unreachable-branches` |

```sh
# Clang / llvm-cov
cmake -S . -B build-cov -DCMAKE_BUILD_TYPE=Debug \
  -DCMAKE_CXX_FLAGS="-O0 -g -fprofile-instr-generate -fcoverage-mapping"
cmake --build build-cov
LLVM_PROFILE_FILE="build-cov/prof/default-%p-%m.profraw" ctest --test-dir build-cov
llvm-profdata merge -sparse build-cov/prof/*.profraw -o build-cov/prof/default.profdata
llvm-cov report ./build-cov/tests --ignore-filename-regex='(tests|third_party|generated)/' \
  --show-branches=count

# GCC / gcovr
cmake -S . -B build-cov -DCMAKE_CXX_FLAGS="--coverage -O0 -g"
cmake --build build-cov && ctest --test-dir build-cov
gcovr --root . --filter src/ --exclude-unreachable-branches \
  --fail-under-line 80 --html-details coverage.html
```

## Metric selection
| Metric | Use it for | Do not use it for |
|---|---|---|
| Line | CI gate, trend, diff check | proving a condition was tested both ways |
| Function | spotting whole untested files | anything finer; a called-but-bailed function counts |
| Branch | finding untested `if` arms in hand-written logic | gates; compiler-generated branches (destructors, `&&` short-circuits) pollute it |
| Region (llvm-cov) | C++-accurate gap finding: one line, many conditions | cross-compiler comparison; gcov has no regions |

## Exclusion and suppression policy
| Code class | Handling | Mechanism |
|---|---|---|
| `tests/`, `third_party/`, vendored, generated protobuf/IDL output | exclude from every number | `--ignore-filename-regex` / gcovr `--filter` only — path rules, never per-line |
| Unreachable defensive branches (`__builtin_unreachable`, `default:` on exhaustive switch) | exclude with a one-line reason | `// GCOV_EXCL_LINE` (gcovr) or refactor to `assert`; at most a handful per module |
| Move constructors and operator= exercised only by the standard library | keep counted | prefer a direct test over suppression → cpp-unit-testing |
| Logging and assert-heavy debug paths | exclude the path or delete it | path exclusion in config; never per-line sprawl |

Suppressions live in the report configuration, are listed in `docs/coverage-exclusions.md` with a reason each, and are re-reviewed whenever the total moves more than 2 points.

## Rules
- Never instrument a release or sanitizer build; coverage is its own configuration directory with its own compiler invocation.
- Never mix gcov data with llvm-cov tooling or gate on numbers from two different compilers.
- Never gate on repo-wide branch coverage; gate on diff line coverage and trend the totals.
- Never add a per-line exclusion without a written reason on the line or in the exclusions list; prefer path-level filters.
- Never edit or hand-patch generated coverage output to pass a gate; fix the tests or record the exclusion.
- Prefer llvm-cov over gcov for any C++ codebase with templates or heavy headers; the region model is the only one that matches C++ semantics.
- Never treat 100% line coverage as correctness; it is a gap-finding index, not a quality certificate.

## Done when
- One documented command sequence builds the coverage configuration, runs all suites, and prints a report from a fresh clone.
- The chosen compiler is named, and no coverage flags appear in release or sanitizer configurations.
- A diff-coverage threshold is enforced in CI and demonstrably fails on an uncovered added line.
- `docs/coverage-exclusions.md` lists every exclusion with a reason, and each entry matches one of the four policy classes.
- Uncovered branches in files changed this release are either covered or recorded as named test gaps.
