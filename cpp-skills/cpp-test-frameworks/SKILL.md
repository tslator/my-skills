---
name: cpp-test-frameworks
description: Use when selecting and configuring a C++ test framework and wiring discovery into the build. Covers GoogleTest, Catch2, and doctest selection, fixtures and parameterized tests, test discovery in CMake and Meson, death tests, reporting and CI output. Not for test design (see cpp-unit-testing), mocking frameworks (see cpp-mocking-and-test-doubles), pipeline layout (see cpp-ci-cd).
---

# C++ Test Frameworks

## Scope
In: choosing one test framework for the repository, configuring its features (fixtures, parameterized tests, death tests), wiring per-test discovery into CTest or Meson, and shaping the report CI consumes.
Out (see other skills): what a test asserts and how tests are organized → cpp-unit-testing; substituting dependencies → cpp-mocking-and-test-doubles; cross-component harnesses → cpp-integration-testing; pipeline stages and caching → cpp-ci-cd; coverage instrumentation → cpp-code-coverage; fuzz and property harnesses → cpp-fuzz-and-property-testing; build-system syntax itself → cpp-cmake, cpp-meson-ninja.

## Workflow
1. **Pick one framework** from the selection table. Never mix frameworks in one repository; during a migration freeze the old framework and add new tests only in the chosen one.
2. **Integrate the framework as a dependency** (FetchContent, Conan, vcpkg, or a Meson subproject wrap) so its own CMake/Meson targets are available; the discovery snippets below assume those targets.
3. **Create one test executable per component**, not one giant binary: link failures stay local and parallel execution gets real granularity.
4. **Wire discovery** so every test case is a first-class CTest or Meson test (see Discovery wiring). When the build cross-compiles, use `PRE_TEST` discovery; the default mode runs the test binary at build time and breaks the build.
5. **Structure shared setup** as fixtures; promote to a class fixture only when two or more tests pay the same construction cost. Replace copy-pasted test bodies with parameterized tests (`TEST_P`, `TEMPLATE_TEST_CASE`, doctest `TEST_CASE_TEMPLATE`).
6. **Add death tests only for process-terminating contracts** (`assert`, `std::terminate`, `abort`). Anything that returns an error code is a normal test → cpp-error-handling. Mark death tests with a label so sanitizer and coverage configurations can exclude them; run them with `--gtest_death_test_style=threadsafe` under sanitizers.
7. **Emit machine-readable reports** (JUnit XML) in CI and human-readable output locally; per-test results in CI, not one opaque binary exit code.
8. **Verify**: `ctest --test-dir build -N` (or `meson test --list`) lists every test case by name; the suite passes five consecutive shuffled runs; CI artifacts contain one JUnit XML per test executable.

## Framework selection
| Situation | Framework | Why |
|---|---|---|
| Team needs GoogleMock, broad platform matrix, existing CTest estate | GoogleTest | mock framework ships with it; `gtest_discover_tests` is mature |
| Fast incremental builds, BDD-style sections, tag-based selection | Catch2 | section-based tests, template instantiation tests, native JUnit reporter |
| Compile time dominates (heavy templates, large translation units) | doctest | fastest compile of the three, minimal macro surface |
| Host tests for a target built with exceptions disabled | doctest | assertions degrade to checks under `-fno-exceptions` → cpp-resource-constrained-programming |

Prefer the framework the project already uses unless a row above clearly applies; the migration mechanics belong to cpp-cmake or cpp-meson-ninja.

## Discovery wiring
```cmake
# CMake + GoogleTest: every TEST/TEST_F becomes a CTest test
include(GoogleTest)
add_executable(parser_tests tests/parser_test.cpp)
target_link_libraries(parser_tests PRIVATE parser GTest::gtest_main)
gtest_discover_tests(parser_tests
  DISCOVERY_MODE PRE_TEST          # required when the binary cannot run on the build host
  PROPERTIES LABELS "unit")
```
```cmake
# CMake + Catch2 (its CMake package provides catch_discover_tests)
catch_discover_tests(parser_tests PROPERTIES LABELS "unit")
```
```meson
# Meson: one test() per executable; gtest protocol gives per-test listing
test('parser', parser_tests,
  protocol: 'gtest',               # Catch2 v3 and doctest both speak the gtest protocol
  suite: 'unit', timeout: 60)
```
Fallback when discovery cannot run at all (foreign architecture, no emulator): register one test per executable and dump `--gtest_list_tests` (or `--list-tests`) into the CI log; a coarse suite beats a skipped one.

## Death tests and CI output
| Concern | GoogleTest | Catch2 | doctest |
|---|---|---|---|
| Death test | `EXPECT_DEATH`; style `threadsafe` under sanitizers | none native; test throwing paths instead | none native; subprocess-check pattern |
| JUnit XML | `--gtest_output=xml:report.xml` | `--reporter junit --out report.xml` | `--reporters=junit,console` |
| Shuffle | `--gtest_shuffle --gtest_random_seed=$SEED` | `--order rand --rng-seed $SEED` | `--test-order=rand --rand-seed $SEED` |
| Filter | `--gtest_filter=Parser.*` | `[parser]` tags | `--test-case=Parser*` |

## Rules
- Never mix two test frameworks in one repository outside an explicitly tracked migration.
- Never use build-time test discovery when the test binary cannot execute on the build host; use `PRE_TEST` discovery or per-executable registration.
- Never let CI see only the executable's exit code; the JUnit XML flags above appear in the CI invocation (pipeline wiring itself → cpp-ci-cd).
- Never keep a death test for a failure mode that can be expressed as an error return; death tests are slow and sanitizer-hostile.
- Prefer logging the shuffle seed once per CI run so any shuffled failure is reproducible with the same seed.
- Never report a filtered-out or skipped test as passed; skipped must be visible in the report.

## Done when
- Exactly one framework appears in the build files and dependency manifests.
- `ctest -N` or `meson test --list` shows one entry per test case, matching the count of `TEST`/`TEST_CASE` macros in the tree.
- CI artifacts contain a JUnit XML file per test executable, and a failing test names itself in the CI report.
- The full suite passes five consecutive runs with shuffling enabled at parallelism `-j $(nproc)`.
- A cross-compiled configuration (if the project has one) builds without executing test binaries at build time.
