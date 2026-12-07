---
name: cpp-unit-testing
description: Use when designing isolated tests for C++ functions, classes, templates, and boundary conditions. Covers test-first seams, arrange-act-assert, boundary and equivalence classes, testing templates and constexpr code, deterministic time and randomness, test organization. Not for framework configuration (see cpp-test-frameworks), dependency substitution (see cpp-mocking-and-test-doubles), cross-component verification (see cpp-integration-testing).
---

# C++ Unit Testing

## Scope
In: what one unit test covers and how it is structured, choosing a testable seam before writing code, deriving cases from boundaries and equivalence classes, testing templates and `constexpr` logic, injecting time and randomness for determinism, and laying out test files and case names.
Out (see other skills): runner selection, CTest wiring, and framework options → cpp-test-frameworks; fakes, spies, and link-time substitution → cpp-mocking-and-test-doubles; multi-component flows and service tests → cpp-integration-testing; input generation at scale → cpp-fuzz-and-property-testing; coverage thresholds → cpp-code-coverage.

## Workflow
1. **Pick the seam first**: test through the smallest public interface that exercises the logic. If no seam exists, that is a design signal — introduce a parameter the test can control (an allocator, a clock, a reader) before writing the test → cpp-mocking-and-test-doubles for substitution mechanics.
2. **Derive cases, don't enumerate vibes**: for each input domain list equivalence classes, then test each class once plus every boundary (`0, 1, n-1, n, n+1`, empty/one/many, min/max of the type). A function with a size argument gets tests at 0, 1, and the limit at minimum.
3. **Write one behavior per test** in arrange-act-assert order: arrange builds inputs, act calls exactly one operation under test, assert checks one observable outcome. If a test needs two asserts about different behaviors, split it.
4. **Name the case as a contract**: `Function_Condition_Expected` (e.g., `ParsePort_NonNumeric_ReturnsInvalid`). A failing test name must read as a violated expectation.
5. **Make time and randomness injected, not stubbed globally**: pass a clock or engine as a parameter or template argument; seed every random path from a test-controlled seed. Never call `std::chrono::system_clock::now()` or default-construct `std::mt19937` inside code under test.
6. **Test templates at instantiation points**: compile-time contracts become `static_assert` lines beside the template; runtime behavior gets tests for a representative instantiation set (integral, floating, class type, and one type exercising move-only or throwing semantics).
7. **Test `constexpr` twice**: `static_assert` on constant expressions proves the compile-time path; the same cases run at runtime to catch divergence when the function is called with non-constant arguments (C++23 `std::is_constant_evaluated` branches especially).
8. **Verify**: rerun the suite twice and after shuffling; any flake is a bug in the test or the code — fix it before adding the next test, and record coverage gaps only as follow-ups → cpp-code-coverage.

## Case derivation table
| Domain | Minimum cases |
|---|---|
| Integer parameter | min, -1, 0, 1, typical, max, overflow-triggering value |
| Container/string input | empty, one element, typical, size limit, with embedded `\0` for byte APIs |
| Enum or flag set | each enumerator, an invalid value if the type allows it, flag combinations |
| Parsed text | valid, each malformed variant, trailing junk, locale-sensitive characters |
| Optional/expected return | value present, error present, and (expected types) moved-from or engaged-state checks |

## Deterministic time and randomness
```cpp
struct FixedClock {                    // inject instead of calling now()
    std::chrono::steady_clock::time_point t{};
    std::chrono::steady_clock::time_point now() noexcept { return t; }
};
auto rng = std::mt19937{std::mt19937::result_type{42}};  // fixed seed per test
```
- One fixed seed per test, never a time-derived seed; a green suite must be byte-reproducible.
- For code wrapping `std::random_device` or OS entropy, inject the engine at the seam; do not intercept syscalls in unit tests → cpp-mocking-and-test-doubles.

## Testing templates and constexpr
```cpp
static_assert(std::is_same_v<decltype(clamp_to<int>(3.7)), int>);
static_assert(!trait_v<NonCopyable>);          // compile-time contract
static_assert(parse("42").value() == 42);      // compile-time path
TEST(ParseTest, RuntimeMatchesConstexpr) {     // same case at runtime
    EXPECT_EQ(parse("42").value(), 42);
}
```
- Put `static_assert` lines next to the template, not only in tests: they fail at the use site with the real type.
- Test SFINAE/constraint boundaries with `static_assert(trait<T>)` and `static_assert(!trait<U>)` pairs; a concept that accepts too much is a bug with no runtime symptom.
- C++20 `consteval` functions are tested exclusively at compile time; C++23 `std::expected`-returning `constexpr` code needs both halves of the pair above.

## Test organization
- One test file per module, mirroring the source tree (`src/net/parse.cpp` → `tests/net/parse_test.cpp`); shared fixtures live in a `tests/support/` header, not in each file.
- Fixture setup belongs in arrange or the fixture constructor; a test with 40 lines of arrange is testing the fixture, not the unit.
- Prefer value types and stack construction in tests; a test needing heap setup is usually probing a seam that should take the collaborator directly.

## Rules
- Never sleep, read wall-clock time, or use unseeded randomness in a unit test; inject a clock and a seeded engine.
- Never assert on private members; if the behavior is invisible through the interface, the seam is wrong, not the assertion.
- Never share mutable state between test cases; each test constructs its own inputs so shuffling cannot break it.
- Never test the framework (assert macros, mock bookkeeping) beyond one smoke test that the runner works.
- Prefer table-driven cases (a parameterized test over the derivation table) over copy-pasted near-duplicates.
- Prefer testing through the public header of the module; reaching into internal linkage symbols means the unit is misdrawn → cpp-code-organization.
- Never mark a flaky test "re-run 3 times"; find the nondeterminism (time, seed, thread, static init order) and remove it.

## Done when
- Every public function with branching logic has at least one test per equivalence class and one per boundary from the derivation table.
- The suite passes twice in a row and under case shuffling with zero flakes, on a machine with a different clock than the author's.
- All time and random inputs enter through injected parameters; grep finds no direct `now()` or default-seeded engine use in tested code.
- Every template has compile-time contract `static_assert`s and at least one runtime test per representative instantiation.
- Test file names mirror source paths, and each test name reads as `Function_Condition_Expected`.
