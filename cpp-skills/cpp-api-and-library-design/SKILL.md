---
name: cpp-api-and-library-design
description: Use when designing C++ interfaces with clear contracts, ownership, and compatibility boundaries. Covers API surface minimization, parameter passing conventions, error contracts, versioned interfaces, pimpl and stability, dependency direction, documented pre and postconditions. Not for symbol-level ABI mechanics (see cpp-abi-and-binary-compatibility), packaging and distribution (see cpp-libraries-and-packaging), pattern selection (see cpp-design-patterns).
---

# C++ API and Library Design

## Scope
In: what a C++ library exposes and how — public header selection, API surface minimization, parameter-passing conventions, return and ownership conventions, error contract selection at the interface level, deprecation and interface versioning policy, pimpl as a stability boundary, dependency direction of public headers, precondition and postcondition documentation.
Out (see other skills): symbol visibility, name mangling, and ABI checking → cpp-abi-and-binary-compatibility; building and publishing packages → cpp-libraries-and-packaging; choosing structural patterns → cpp-design-patterns; exception-versus-error-code mechanics → cpp-error-handling; header and namespace layout inside a module → cpp-code-organization; ownership design of value types → cpp-value-semantics-and-initialization.

## Workflow
1. **Define the consumer story first**: name the two or three calls a real caller makes. Anything not on that path starts private, internal, or hidden; adding surface later is cheap, removing it is a breaking change.
2. **Draw the public header set** as the minimal closure a consumer may include. Every header either appears in the story or is internal; mark the boundary in the layout and enforce it in review. Seam design for tests → cpp-mocking-and-test-doubles.
3. **Apply the parameter-passing table** to every signature. When a parameter fits two rows, the sink row (take by value, move) and the view row (`string_view`, `span`) win over `const T&`.
4. **Pick one error contract per API layer** and write it down: exceptions, `std::error_code`, or an expected-style result. Each public function then documents which failure mode it uses and whether it is `noexcept`. Choosing and implementing the mechanism → cpp-error-handling; this skill only fixes what the interface promises.
5. **State ownership at every boundary that transfers it**: a returned raw pointer or reference means "borrowed, caller must not free"; transfer goes through `unique_ptr` by value or a move-only type. Never signal ownership with a comment alone.
6. **Decide stability per class** with the pimpl table: pimpl only where the type crosses a shared-library boundary or its private members churn faster than the release cadence. Compile-firewall without a stability need → cpp-code-organization.
7. **Set the compatibility policy before release**: semantic versioning on the source contract, `[[deprecated("replacement")]]` with a removal version for anything on its way out, and a written rule for what counts as major. Symbol-level enforcement → cpp-abi-and-binary-compatibility.
8. **Document pre and postconditions** on each public function: valid input ranges, thread-safety promise, complexity when it matters, and what the object's state is after a failure.
9. **Verify**: a consumer target that includes only the public headers builds against the exported interface only; every public signature passes the table and error-contract review; the deprecation policy is written, not implied.

## Parameter-passing conventions
| Parameter role | Signature | Rule |
|---|---|---|
| Small scalar (`int`, enum, pointer-sized) | by value | copying is free; `const` on by-value params is noise |
| Expensive input, callee does not store | `const T&` | pair with a lifetime note when `T` may view external data |
| Text input | `std::string_view` | accepts literals, `std::string`, and buffers; never store it without copying |
| Contiguous input | `std::span<const T>` | replaces `const T*, size_t` pairs |
| Sink (callee stores or consumes) | by value + `std::move` | one allocation path for strings and containers |
| Optional input | `std::optional<T>` | not a bare pointer whose null means "absent" |
| Output | return value | out-parameters only for multiple results or in/out reuse |
| Callback | `std::function<...>` at the boundary | templates only when profiling shows the indirection matters → cpp-templates-and-concepts |

## Stability boundary decision
| Situation | Boundary | Why |
|---|---|---|
| Header-only or statically linked internally | plain class, private members free | recompilation is the upgrade path; pimpl pays for nothing |
| Shared library with binary consumers | pimpl (or a C-style handle) | private churn stops forcing consumer rebuilds → cpp-abi-and-binary-compatibility |
| Private members churn every release, hot path | redesign before pimpl | pimpl adds an allocation and indirection; move the volatile part behind an interface instead |
| Compile time hurts across a large tree | pimpl as compile firewall | the win is build time, not stability → cpp-code-organization |

## Dependency direction
- Public headers include only: the standard library, your own public headers, and public headers of declared dependencies. An internal header reachable from a public one is now public.
- Forward-declare in headers, include in sources; a public header that forward-declares a third-party type has taken on its completeness rules.
- Dependencies appear in the exported interface exactly where the public headers need them; consumers must not add include paths by hand.

## Rules
- Never expose a class from a header that no consumer story needs; every public symbol is a maintenance debt with interest.
- Never mix error mechanisms in one layer: a function either throws, returns an error code, or is documented `noexcept` — never "maybe throws".
- Never transfer ownership through a raw pointer or reference; use `unique_ptr` by value or a move-only type.
- Never return a reference or pointer into a temporary, and never document "caller must delete" — encode lifetime in the type → cpp-raii-and-ownership.
- Never add a pimpl to a type whose stability nobody depends on; it is a permanent allocation and indirection tax.
- Never break a published contract without deprecation first: `[[deprecated]]` in one release, removal in the next major at the earliest.
- Prefer free functions and small composable types over grab-bag classes; a class earns members by holding state.
- Prefer documenting thread-safety per function (none, const-safe, all) over a project-wide promise that is usually wrong.

## Done when
- The public header set is listed, and a test target that includes only those headers compiles and links against the exported interface.
- Every public signature matches the parameter-passing table; no by-value large-struct inputs and no `const T&` sinks remain.
- Each public function documents its error mode, `noexcept` status, and pre and postconditions; no function has an undeclared failure path.
- Every ownership-transferring boundary uses a move-only type; `grep` finds no "caller must free/delete" comments.
- Pimpl appears only on types justified by the stability table, and each use names its reason in a comment.
- The versioning and deprecation policy is written down, and every deprecated API names its replacement and removal version.
