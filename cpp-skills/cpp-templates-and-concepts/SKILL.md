---
name: cpp-templates-and-concepts
description: Use when implementing generic code with templates, concepts, and type traits. Covers concept design and constraints, requires clauses versus SFINAE, CTAD, tag dispatch versus if constexpr, readable template diagnostics, explicit instantiation and compile-time cost. Not for constant evaluation strategy (see cpp-compile-time-programming), runtime polymorphism (see cpp-object-oriented-design), container and iterator selection (see cpp-containers-and-algorithms).
---

# C++ Templates and Concepts

## Scope
In: concept design and constraint syntax, requires clauses versus SFINAE, class template argument deduction and deduction guides, tag dispatch versus `if constexpr`, keeping template diagnostics readable, explicit instantiation and compile-time cost control.
Out (see other skills): constexpr/consteval strategy → cpp-compile-time-programming; virtual dispatch and class hierarchies → cpp-object-oriented-design; choosing containers, iterators, and algorithms → cpp-containers-and-algorithms; type-erasure API decisions → cpp-api-and-library-design.

## Workflow
1. **Confirm templates are the right tool**: if the variants are chosen at runtime behind a stable interface, prefer virtual dispatch → cpp-object-oriented-design. Templates pay off when types are known at each call site or the set is closed at compile time.
2. **Pick the constraint mechanism by standard** (table below). On C++20 write concepts and requires clauses; on C++17 fall back to type traits plus `static_assert`; never ship an unconstrained public template where a caller mistake produces a wall of errors.
3. **Model semantic concepts, not syntax**: name a concept after the contract the type fulfils and express it as a requires expression over operations, so implementations may vary; do not detect incidental member names.
4. **Constrain at the interface**: put constraints on the declaration so overload resolution can reject the candidate and alternatives remain selectable; a `static_assert` in the body fires only after selection.
5. **Choose the branching strategy**: `if constexpr` for orthogonal compile-time flags; tag dispatch only where you must stay C++14-compatible or genuinely need overload-set selection, such as iterator categories.
6. **Make CTAD work or write the guide**: when constructor arguments do not reveal the template arguments (pointer plus count, size hints, iterator pairs), add a deduction guide beside the class definition.
7. **Budget compile time**: measure with `-ftime-trace` (Clang) or `-ftime-report` (GCC); when the instantiation set is closed, move definitions into a source with explicit instantiation and expose `extern template` in the header.
8. **Verify**: a misuse test fails with the concept name in the first error lines, the positive suite compiles inside the time budget, and public headers expose no implementation traits.

## Constraint mechanism by standard
| Standard | Mechanism | Notes |
|---|---|---|
| C++11/14 | `std::enable_if_t` plus traits; detection idiom with `std::void_t` | errors point at substitution failure; keep one named trait per concept |
| C++17 | `static_assert` on traits inside the body | rejects after selection — the error lands inside the template and overloads cannot recover |
| C++20 | concept plus requires clause | preferred: named constraints appear in diagnostics and participate in overload resolution |
| C++20 standard library | `std::integral`, `std::ranges::range`, `std::sortable` | reuse standard concepts instead of writing your own |

## Constraints, branching, and CTAD
```cpp
// Semantic concept: what the type does, not which members it happens to have.
template <typename T>
concept Costly = requires (const T& t) {
    { t.cost() } -> std::same_as<double>;
};

template <Costly T>                       // constrained in the signature:
double total(const std::vector<T>& v);    // wrong types fail here, by name

// if constexpr for orthogonal flags; tag dispatch only for overload sets.
template <std::forward_iterator It>
auto distance_hint(It first, It last) {
    if constexpr (std::random_access_iterator<It>) return last - first;
    else return std::distance(first, last);
}

// CTAD guide when constructor arguments do not reveal the template arguments:
template <typename T> Ring(T*, std::size_t) -> Ring<T>;
```

## Compile-time cost control
| Lever | When it applies | Effect |
|---|---|---|
| explicit instantiation in a source | closed set of instantiated types | definitions leave the header; each instantiation compiles once |
| `extern template` in the header | paired with the row above | stops implicit re-instantiation in every consuming TU |
| `-ftime-trace` / `-ftime-report` | a TU feels slow | names the template that dominates the build |
| precompiled headers; modules (GCC 14+, Clang 16+) | heavy standard-library use | fallback when explicit instantiation is impossible |

## Rules
- Never write new `enable_if` SFINAE in C++20 code; concepts give the same power with readable errors.
- Never constrain on incidental members or private details via the detection idiom; constrain on the operations the generic code actually calls.
- Never leave a public template unconstrained "to be permissive"; unconstrained means every misuse becomes an error inside the body.
- Prefer requires clauses on the declaration over `static_assert` in the definition so constrained overloads remain selectable.
- Prefer standard-library concepts (`std::integral`, `std::ranges::range`, `std::three_way_comparable`) over hand-rolled equivalents.
- Never place explicit definitions in a header for a closed instantiation set; pair explicit instantiation with `extern template` declarations.
- Every public concept and constrained template gets at least one negative test asserting the wrong type is rejected.

## Done when
- Every public template is constrained, and a misuse test produces an error naming the concept within the first few lines.
- No `enable_if` or raw SFINAE remains on C++20 targets except at a documented C++17 compatibility seam.
- `-ftime-trace` or `-ftime-report` shows no single template dominating a TU without a recorded reason; closed instantiation sets use explicit instantiation plus `extern template`.
- CTAD succeeds without explicit template arguments at every documented call site, or the required deduction guide is documented.
- Each public concept has a passing negative test in the suite.

