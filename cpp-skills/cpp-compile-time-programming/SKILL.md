---
name: cpp-compile-time-programming
description: Use when moving computation from runtime to constant evaluation in C++. Covers constexpr and consteval design, constinit, compile-time data generation, template metaprogramming restraint, constexpr debugging and diagnostics. Not for template constraint design (see cpp-templates-and-concepts), measured performance work (see cpp-benchmarking), build-time code generation wiring (see cpp-cmake).
---

# C++ Compile-Time Programming

## Scope
In: choosing between `constexpr`, `consteval`, and `constinit`; designing constant-evaluated functions and data; generating and validating tables at compile time; restraining template metaprogramming; making constant-evaluation failures readable.
Out (see other skills): concepts, requires clauses, and trait design → cpp-templates-and-concepts, proving a runtime speedup → cpp-benchmarking, code generators and build steps that emit sources → cpp-cmake, optimization-level policy → cpp-compiler-linker-usage, testing constexpr code as behavior → cpp-unit-testing.

## Workflow
1. **State why constant evaluation is wanted** before writing it: it removes a measured runtime cost, validates data that would otherwise fail at runtime, or turns a runtime error into a compile error. None of these → keep the code at runtime.
2. **Pick the specifier** from the table below. Default to `constexpr`; reach for `consteval` only when a runtime call would be a bug; use `constinit` only to forbid dynamic initialization of a global.
3. **Prefer constexpr functions over template machinery.** Loops, branches, and `std::array` inside a constexpr function replace type-list and recursion idioms; if you catch yourself building a `typename …::rebind<…>` tower, stop → cpp-templates-and-concepts.
4. **Generate data at compile time** when it is derived (tables, CRCs, state machines): write the generator as a constexpr function, instantiate it in a `static constexpr` object, and validate with `static_assert`. Generation that needs files, scripts, or the network is a build step → cpp-cmake.
5. **Fix global initialization** with `constinit` where dynamic-init order or static-destruction-order hazards exist; pair it with a constexpr constructor so initialization is constant, not deferred.
6. **Design for diagnostics**: keep each constexpr function small, put validation in one short helper so the failing line is the assert, and give every `static_assert` a message naming the violated invariant.
7. **Gate compile-time cost**: time a clean build before and after adding heavy constant evaluation; if the build regresses materially, shrink iteration bounds, hide generators in `detail`, or hand the constraint problem back → cpp-templates-and-concepts.
8. **Verify**: the constant actually evaluates (it appears in a `static_assert` or `consteval` call), the same function is unit-tested at runtime → cpp-unit-testing, and the build-time delta is recorded.

## constexpr versus consteval versus constinit
| Specifier | Meaning | Use when | Misuse signal |
|---|---|---|---|
| `constexpr` function | callable at compile or run time | the same logic serves both worlds | you never call it at runtime and never force compile time |
| `consteval` function | compile-time only | a runtime fallback would silently hide a bug (table indices, magic constants) | you added it "for optimization" — it is a correctness tool |
| `constexpr` variable | constant expression | the value must be usable where constants are required | it needs a runtime input |
| `constinit` variable | static storage, no dynamic init | a global must avoid init-order and teardown-order hazards | you expect a constant expression — `constinit` does not give one |

## Compile-time data generation
```cpp
constexpr auto make_crc_table() {
    std::array<uint32_t, 256> t{};
    for (uint32_t i = 0; i < 256; ++i) { /* polynomial step */ }
    return t;
}
inline constexpr auto crc_table = make_crc_table();
static_assert(crc_table[0] == 0u && crc_table[1] != 0u, "CRC table generation broken");
```
- The table is built once at compile time; the `static_assert` makes a generator bug a compile error, not a corrupt binary.
- Keep generated tables in headers only when consumers need them inline; otherwise emit them from a build step → cpp-cmake.
- Bound every constexpr loop with a fixed limit; input-dependent iteration counts are a compiler-hang risk, not a feature.

## Diagnostics for constant-evaluation failures
| Symptom | Fix |
|---|---|
| "call to constexpr function is not a constant expression" | split the function so the failing sub-expression sits in its own constexpr helper |
| Template backtrace 30 frames deep | move logic out of type recursion into constexpr functions on values → cpp-templates-and-concepts |
| Silent wrong table | add `static_assert` with a message at the point of use, not only inside the generator |
| Error only in optimized builds | the value was runtime-evaluated; force it with a `consteval` wrapper or a `static_assert` |
| Build time explodes after adding tables | shrink iteration bounds, mark generators `detail::`, and re-check the claim with measurement → cpp-benchmarking |

## Rules
- Never use template metaprogramming where a constexpr function over values does the job; prefer values over types.
- Never mark a function `consteval` unless a runtime call would be a bug; it removes caller flexibility.
- Never treat `constinit` as `constexpr`; it fixes initialization order and nothing else.
- Never leave a generated compile-time table unvalidated; every generator has a `static_assert` on its output.
- Never run unbounded or runtime-input-dependent loops in constant evaluation; iteration counts are fixed constants.
- Prefer keeping constant-evaluated helpers in a `detail` namespace so user-facing errors point at the wrapper, not the machinery.
- Prefer recording clean-build time before and after any change that adds heavy constant evaluation; shrink or revert on material regressions.

## Done when
- Every constant-evaluated value is proven constant by a `static_assert` or `consteval` call at its point of use.
- Each `static_assert` added carries a message naming the invariant it protects.
- No new type-level recursion (type lists, deep `::type` chains) was added where a constexpr function would do.
- Clean-build time before and after is recorded, and the delta is within the project's tolerance.
- Globals made `constinit` have constexpr constructors and no dynamic-initialization side effects remain.
- The same functions are exercised at runtime by unit tests, so behavior is not only compile-time-verified.
