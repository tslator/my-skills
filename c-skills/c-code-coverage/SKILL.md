---
name: c-code-coverage
description: Use when measuring and enforcing coverage. Covers gcov and lcov setup, line versus branch versus decision coverage, exclusions and generated code, thresholds and trend tracking, coverage in CI, reading what coverage does not prove. Not for the test design itself (see c-unit-testing, c-safety-test-design), pipeline plumbing (see c-ci-cd), fuzz corpora (see c-fuzz-testing).
---

# Code Coverage

## Scope
In: instrumenting a build, producing a coverage report, deciding what to exclude, and
turning coverage into a useful gate.
Out (see other skills): what to test and how to structure it → c-unit-testing, pipeline
jobs and caching → c-ci-cd, fuzz corpora and coverage-guided fuzzing → c-fuzz-testing,
sanitizer build flags → c-sanitizers-and-runtime-checks.

## Workflow
1. **Instrument a dedicated build.** Coverage flags change codegen; never measure coverage
   on the same build you ship or benchmark. Use a `Coverage` build type with
   `-O0 -g --coverage` (GCC/Clang) or `/coverage` (MSVC).
2. **Run the suite, then collect.** One run per configuration; mixing instrumented runs of
   different builds into one `.gcda` set produces numbers nobody can interpret.
3. **Report branch coverage, not just lines.** Line coverage hides the whole class of
   "condition evaluated but the false side never taken".
4. **Exclude what should not be covered** (generated code, vendored trees, defensive aborts)
   with a written reason, then treat the remaining number as the promise.
5. **Gate on the delta, not on a global number.** New or changed lines must be covered;
   a legacy baseline of 40% does not have to jump overnight.
6. **Verify the instrumentation is real**: a coverage run that reports 0 lines for a file
   that definitely ran means the object files and `.gcda` paths do not match.

## Producing the numbers
```bash
# GCC or Clang, one build directory per configuration
cmake -S . -B build-cov -DCMAKE_C_FLAGS="--coverage -O0 -g" -DCMAKE_BUILD_TYPE=
cmake --build build-cov
ctest --test-dir build-cov --output-on-failure
lcov --capture --directory build-cov --output-file cov.info \
     --rc branch_coverage=1 --ignore-errors mismatch,empty,unused
lcov --remove cov.info '/usr/*' '*/third_party/*' '*/tests/*' --output-file cov.info
genhtml cov.info --output-directory cov-html --rc branch_coverage=1
lcov --list cov.info            # the number to put in the review
```
Meson does the same with `meson setup build-cov -Db_coverage=true && meson test coverage`.
Clang users may prefer `llvm-cov gcov` plus `llvm-cov report` for faster merges and
function-level totals.

## What each metric actually means
| Metric | Counts | Blind spot |
|---|---|---|
| Line | statements executed | a line with `a && b` counts as covered after one evaluation |
| Branch | each taken/not-taken edge of a condition | short-circuit combinations (`a && b` needs both `a` false and `a` true with `b` false) |
| Decision (MC/DC) | each condition independently affecting the outcome | what safety standards ask for; expensive, rarely default |
| Function | at least one call | a function entered once and returned early looks "covered" |
| Path | combinations of branches | explodes; fuzzers approximate it instead |

Coverage says a line ran. It never says the assertion was strong, the value correct, or the
cleanup path exercised in a state where it mattered. Treat 100% as a hint to look for
missing assertions, not as proof of correctness.

## Exclusions worth making
- Generated sources (`configure_file` output, protobuf or GPerf code, parser generators).
- Vendored third-party trees and test helpers.
- Unreachable defensive code: `default:` arms of exhaustive switches, allocation-failure
  aborts in code that cannot recover. Either exclude with a comment or make it reachable
  through a fault-injection seam (see c-mocking-and-test-doubles).
- Compiler-emitted glue: `__gcov` helpers, PLT stubs, `abort` paths inside assert macros.
Use `LCOV_EXCL_LINE` / `LCOV_EXCL_START`/`STOP` sparingly — an exclusion is a claim that a
human looked, so it needs a reason on the same line.

## Thresholds and trend
- Gate changed lines: `diff-cover` (or the equivalent in your CI) over the diff between the
  PR and its base, with a threshold near 90% for new code.
- Track the total as a trend line (store `lcov --summary` output as a job artifact per run)
  so a slow decline is visible; a single number in a badge teaches nobody anything.
- Never set the gate to the current value plus zero: it blocks unrelated PRs the day someone
  deletes a covered function. Set it where the project intends to live and add a ratchet
  script that raises it over time.
- Keep coverage out of the fast test job: instrumented builds are slower and produce
  different codegen, so a coverage failure must never be mistaken for a functional failure.

## Rules
- Never measure coverage on a shipped or benchmark build, and never mix `.gcda` files from
  different builds or compilers.
- Never report line coverage alone as "the coverage number"; state branch coverage too.
- Never add an exclusion without naming the reason on the same line or in the exclusion list.
- Never gate on a global threshold that a contributor cannot influence from their diff.
- Never treat a coverage gap as the bug report: the follow-up is a missing test (see
  c-unit-testing), not a higher percentage.
- Never delete a test because it stopped raising coverage; it may be the only guard on a
  regression path.

## Done when
- A dedicated coverage build produces an HTML report plus a summary line in the job log.
- Branch coverage is enabled and reported, and exclusions each carry a written reason.
- The CI gate fails when changed lines are uncovered, and passes on an unrelated PR.
- The trend artifact exists, so the number for this commit can be compared with last month.
