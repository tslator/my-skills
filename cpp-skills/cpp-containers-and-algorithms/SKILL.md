---
name: cpp-containers-and-algorithms
description: Use when selecting containers, iterators, algorithms, and ranges for C++ workloads. Covers container selection and invalidation rules, iterator categories, algorithm composition and projections, ranges pipelines, string_view and span usage, allocation-aware choices. Not for custom allocators and pools (see cpp-memory-and-allocation), measured container tuning (see cpp-benchmarking), generic API constraints (see cpp-templates-and-concepts).
---

# C++ Containers and Algorithms

## Scope
In: choosing containers for an access pattern, iterator categories and invalidation rules, composing standard algorithms with projections, ranges pipelines, `string_view` and `span` at interfaces, allocation-aware container choices.
Out (see other skills): custom allocators and pools → cpp-memory-and-allocation; measured micro-tuning of a specific container → cpp-benchmarking; writing concepts and constraints for generic APIs → cpp-templates-and-concepts; ownership of what a container holds → cpp-raii-and-ownership; fixed-capacity containers under hard budgets → cpp-resource-constrained-programming.

## Workflow
1. **Start from the access pattern**, not habit: match the row in the selection table; `std::vector` is the default until a concrete requirement (pointer stability, ordered keys, cheap middle splice) forces something else.
2. **Take non-owning views at boundaries**: `std::string_view` for read-only text, `std::span` (C++20) for contiguous buffers; pass by value, and never store a view over data the holder does not keep alive.
3. **Prefer algorithms over raw loops**: `find`, `count`, `transform`, `copy` state intent and are easier to review; compose two or more stages as a ranges pipeline on C++20 (GCC 11+, Clang 15+, MSVC 19.30+), otherwise use nested algorithm calls.
4. **Use projections instead of tuple-comparing lambdas**: `std::ranges::sort(people, {}, &Person::age)` on C++20; a comparator lambda on C++17.
5. **Apply invalidation rules wherever mutation meets iteration**: `std::erase_if` (C++20) or the erase-remove idiom instead of a hand-written loop that erases; consult the table for every other mutating loop.
6. **Make allocation behavior explicit**: `reserve()` when the count is known; prefer a sorted vector plus binary search over `std::set` for build-once-query-many data; choose node-based containers only for pointer stability or heavy middle insertion.
7. **Verify**: each container choice matches a table row or a benchmark note, no view outlives its source, and the algorithm pipeline allocates no more than the loop it replaced.

## Container selection
| Access pattern | Container | Watch out for |
|---|---|---|
| sequential scan, append | `vector` | reallocation invalidates all iterators and references — reserve first |
| insert/erase at both ends | `deque` | not contiguous; a `span` over it is wrong |
| key lookup, order irrelevant | `unordered_map` | rehash invalidates iterators; keys need a hash and `==` |
| ordered keys or range queries | `map`, or sorted `vector` | sorted vector usually wins for build-once-query-many |
| pointer stability with middle inserts | `list` / `forward_list` | rarely justified; cache misses usually dominate |
| fixed set known at compile time | `std::array` | no allocation, no invalidation |

## Invalidation rules that bite
| Operation | What is invalidated |
|---|---|
| `vector` `push_back`/`insert` | all iterators and references on reallocation; from the insertion point onward otherwise |
| `deque` `push_back`/`push_front` | all iterators; references survive |
| `unordered_map` `insert` | iterators only when a rehash occurs; references and pointers stay valid |
| `map`/`set` `erase` | only the erased iterator; `erase` returns the next one (C++11) |
| any erase inside a hand-written loop | use `std::erase_if`, erase-remove, or erase-returns-next |

Iterator categories (input, forward, bidirectional, random-access, plus C++20 `std::contiguous_iterator`) decide which algorithms compile: `std::sort` needs random access, `std::reverse` needs bidirectional. On C++20 constrain parameters with the standard iterator concepts → cpp-templates-and-concepts.

## Algorithms and ranges
```cpp
// C++20: lazy pipeline with projections — no temporaries, no tuple-comparing lambda.
auto names = people
    | std::views::filter([](const Person& p) { return p.active(); })
    | std::views::transform([](const Person& p) { return std::string_view{p.name}; });
std::ranges::sort(people, std::ranges::greater{}, &Person::last_name);
std::erase_if(people, [](const Person& p) { return !p.active(); });

// C++17 equivalents: comparator lambda, erase-remove idiom.
people.erase(std::remove_if(people.begin(), people.end(), pred), people.end());
std::sort(people.begin(), people.end(),
          [](const Person& a, const Person& b) { return a.last_name < b.last_name; });
```

## Rules
- Never return or store a `string_view` or `span` over a temporary or a local; return `std::string`/`std::vector` unless the source provably outlives the view.
- Never erase from a container inside a hand-written iteration loop; use erase-remove, `std::erase_if`, or the erase-returns-next pattern.
- Never assume `unordered_map` iteration order is stable across runs, builds, or standard-library versions.
- Never build a `span` over a `deque` or any non-contiguous container; span requires contiguous storage.
- Prefer `vector` as the default container; justify every other choice with an access-pattern row or a benchmark, not folklore.
- Prefer ranges pipelines for two-or-more-stage composition on C++20; keep single `std::` algorithm calls for one-shot operations.
- Prefer `reserve()` when the element count is known; do not call `shrink_to_fit` to "return memory" without a measurement.

## Done when
- Every container choice matches an access-pattern row above or carries a benchmark note (cpp-benchmarking).
- No `string_view` or `span` parameter or member can outlive its source; call sites were checked or lifetimes made explicit.
- No raw loop remains that an algorithm or ranges pipeline expresses; surviving loops carry a comment saying why.
- Every mutation-during-iteration site uses erase-remove, `std::erase_if`, or erase-returns-next.
- Known-size containers call `reserve()`, and a heap profile shows no avoidable reallocation churn.

