---
name: c-unit-testing
description: Use when testing C functions and modules in isolation. Covers framework selection among Unity, Check, CMocka, and Criterion, test file layout, assertions and fixtures, parameterized and property-style cases, wiring tests into the build and CTest. Not for test doubles (see c-mocking-and-test-doubles), cross-component tests (see c-integration-testing), coverage policy (see c-code-coverage), safety-grade MC/DC and boundary test design (see c-safety-test-design).
---

# Unit Testing

## Scope
In: testing one C function or module in isolation — framework choice, test layout,
assertions, fixtures, parameterized and property-style cases, and build wiring.
Out (see other skills): seams, stubs, and fakes → c-mocking-and-test-doubles, tests
across modules or services → c-integration-testing, coverage measurement and thresholds →
c-code-coverage, firmware-on-hardware rigs → c-embedded-testing, fuzz harnesses →
c-fuzz-testing.

## Workflow
1. **Make the code testable before writing tests**: each testable unit takes its inputs as
   arguments and returns results, so no double is needed. If a function reads a global or
   the clock, inject that value instead (see c-mocking-and-test-doubles).
2. **Pick one framework** with the table below and record the choice in the build. Do not
   mix frameworks in one project.
3. **Mirror the source tree in the test tree**: `src/widget.c` → `tests/test_widget.c`, one
   test binary per module, plus a runner target that builds and runs everything.
4. **Write the failing case first** for a bug fix, name the test after the behavior
   (`test_parse_rejects_truncated_frame`), and keep one assertion cluster per test so a
   failure names one behavior.
5. **Add fixtures** for shared setup/teardown; a test that allocates must free in
   teardown, and teardown must run on assertion failure too.
6. **Wire it into the build and CI** so `ctest` / `meson test` / `make check` runs
   everything and a nonzero exit fails the pipeline. Run the suite under a sanitizer.
7. **Verify**: deleting a line of production code must break at least one test; a suite
   that passes with any line removed is not testing that line.

## Framework choice
| Situation | Framework | Why |
|---|---|---|
| Small project, embedded, or no dependency wanted | Unity | Two files, no build system needs, runs anywhere |
| Linux userspace library, want fixtures + benchmark | Check | Mature fixtures, forked tests isolate crashes |
| Need mocking in the same tool | CMocka | Built-in wrap-based mocking, CMake-friendly |
| Rich assertions, parameterized and property tests | Criterion | `cr_assert_*` set, `cr_assert_eq` prints both values, fork isolation |
| No framework allowed at all | Hand-written `assert`-style harness | Only when the project cannot take a test dependency |

Prefer a framework over a hand-rolled harness: crash isolation (fork per test) and
diff-printing assertions are the two features worth having.

## Layout and wiring
```text
src/widget.c            tests/test_widget.c
include/project/widget.h tests/helpers.h      # shared test utilities only
```
```cmake
# CMake: one test binary per module, registered with CTest.
add_executable(test_widget tests/test_widget.c)
target_link_libraries(test_widget PRIVATE project_widgets)
add_test(NAME widget COMMAND test_widget)
set_tests_properties(widget PROPERTIES ENVIRONMENT "TZ=UTC")
```
Meson equivalent: `test('widget', exe_widget)`; plain Make: a `check` target that depends
on `all` and runs each test binary, failing on the first nonzero exit.

## Assertions and fixtures
- Use the equality assertion that prints values (`cr_assert_eq`, `ck_assert_int_eq`,
  `TEST_ASSERT_EQUAL_INT`) — never a bare truth test for a comparison.
- Compare memory with a length, not `strcmp`, for buffers that may contain NUL.
- Floating-point comparisons always use an epsilon form (`cr_assert_double_eq(a, b, 1e-9)`).
- Fixtures: `tcase_add_checked_fixture` (Check), `CR_INIT/CR_FINI` or per-suite setup
  (Criterion), `setUp`/`tearDown` (CMocka). Teardown must be safe when the body aborted.
- A test must not depend on another test's state or on execution order; run suites in
  random or reversed order once to prove it.

## Parameterized and property-style cases
- Table-drive the boring cases: a static array of `{input, expected}` structs plus one
  loop with an index in the failure message. This is cheaper than a framework feature and
  portable to every framework.
- Property-style: generate inputs with a seeded PRNG, assert the invariant (round-trip,
  no crash, monotonic size), and print the seed on failure so it reproduces. Keep the seed
  in the test name or output. This is the step before a real fuzz harness (c-fuzz-testing).
- Boundary cases are mandatory for any function with a length or count: 0, 1, max, max+1,
  and one value that overflows the destination by exactly one byte.

## Rules
- Never ship a test that writes outside the build directory; use a per-test temporary
  directory and remove it in teardown.
- Never sleep in a test; drive time from an injected clock.
- Never leave a test that passes for the wrong reason: after writing it, break the code
  deliberately and confirm the test fails.
- Never assert on log text or error-message wording; assert on return codes and state.
- Every test binary must exit nonzero on failure and must run in under about ten seconds;
  anything slower belongs in an integration suite.
- Run the whole suite under the sanitizer flags from c-sanitizers-and-runtime-checks in CI,
  not only on the developer machine.

## Done when
- `ctest` (or `meson test` / `make check`) builds and runs every test binary and fails the
  build on any failure.
- Each public function has at least one test for its success path, its error path, and its
  boundary inputs.
- Every allocation made in a test is freed in teardown, and a sanitizer run of the suite is
  clean.
- Mutation spot-check: three deliberate one-line breakages in production code each caused a
  named test failure.
