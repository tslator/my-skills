---
name: cpp-value-semantics-and-initialization
description: Use when designing types around copying, moving, initialization, and conversion behavior. Covers rule of zero and five, move semantics, perfect forwarding, explicit constructors and narrowing, class invariants and self-consistency, swap and comparison. Not for heap ownership and smart pointers (see cpp-raii-and-ownership), allocator and pool strategy (see cpp-memory-and-allocation), generic constraints (see cpp-templates-and-concepts).
---

# C++ Value Semantics and Initialization

## Scope
In: designing a class's copy/move/destroy behavior, choosing `=default` versus user-written special members, constructor design (explicit, list-initialization, narrowing), implicit conversion policy, maintaining class invariants through assignment, and providing swap and equality/ordering.
Out (see other skills): owning heap resources via smart pointers → cpp-raii-and-ownership, custom allocators and pools → cpp-memory-and-allocation, constraining templates and writing generic forwarding targets → cpp-templates-and-concepts, error channels for fallible construction → cpp-error-handling, alignment and raw storage → cpp-memory-and-allocation.

## Workflow
1. **Count owned resources first**: if the type owns nothing beyond members, apply rule of zero — declare no special members and let the compiler generate all five. Writing any special member "for completeness" is the top smell; it silently deletes the move operations.
2. **Decide copyability**: value types that model a value (coordinates, money, handles-by-value) are copyable; types wrapping a process, socket, or file are move-only. Encode this with `= delete` on copy, not by leaving it implicit.
3. **If you must write special members, write all five** (rule of five) or delegate everything to one owner member so the compiler can generate them. A user-declared destructor without user-declared moves is a bug: moves silently degrade to copies.
4. **Make moves leave a valid, empty, cheap-to-destroy state** — typically moved-from pointers nulled and size zeroed. Never leave a moved-from object that a destructor cannot safely run on.
5. **Design constructors as invariant-establishing operations**: every constructor either fully constructs or throws. Prefer member initialization lists in declaration order; assign nothing in the body that could have been initialized.
6. **Mark every single-argument constructor `explicit`** unless the implicit conversion is a documented feature of the type's algebra (e.g., `std::string` from `const char*`). Add `explicit(false)` at C++20 when you want the conversion to be self-documenting.
7. **Prefer brace initialization** (`T x{args}`) everywhere narrowing is acceptable to catch; use `T x(args)` or `= args` only where narrowing conversion is intended. Never mix `()` and `{}` for the same member across constructors.
8. **Provide swap as `noexcept`** for move-only or large types, swapping via moves of members; then write copy-and-swap assignment when the type owns resources directly.
9. **Define comparison as one operation**: C++20 — write `operator==` and `auto operator<=>` and let the compiler synthesize the rest; C++17 — write `operator==` and derive `<` etc. from one three-way-style helper. Compare the same tuple of members everywhere.
10. **Verify**: compile with `-Wdeprecated-copy -Wextra` (GCC/Clang) and `/W4` (MSVC); run a test that copies, moves, self-assigns, and destroys every new type under ASan.

## Special-member decision table
| Situation | Declare |
|---|---|
| Members already own everything (containers, smart pointers) | nothing — rule of zero |
| Type owns a raw resource handle | all five, or wrap the handle in a class that owns it → cpp-raii-and-ownership |
| Move-only value (socket, unique buffer) | copy `= delete`, move `= default`, destructor `= default` |
| Polymorphic base | `virtual ~Base() = default;` plus `Base(Base const&) = default; Base& operator=(Base const&) = default;` — never default the moves on a copyable base |
| Trivially copyable POD-like aggregate | nothing; consider making it an aggregate with no user constructors at all |

## Move and forwarding rules of thumb
```cpp
// Move member idiom: noexcept, steal, reset source.
Widget(Widget&& o) noexcept : data_(std::exchange(o.data_, nullptr)), size_(std::exchange(o.size_, 0)) {}

// Perfect forwarding only in templates over unknown types; never for a known parameter type.
template <class... Args>
explicit Holder(Args&&... args) : value_(std::forward<Args>(args)...) {}
```
- A `T&&` parameter in a non-template is a move sink: take by value and move, or take `T&&` and move — never both overloads.
- Never `std::move` a function argument the callee only reads; forwarding references belong on constructors and factory functions only.
- Forwarding constructors on non-template classes are a defect: they hijack copy construction for derived and convertible types.

## Constructor and conversion policy
| Constructor form | Policy |
|---|---|
| `T(Single)` | `explicit` unless the implicit conversion is intentional and documented |
| `T(A, B = 0)` | counts as converting — `explicit` applies too |
| `T(InPlace, Args...)` | tag-argument constructors are fine non-explicit only inside factories |
| `operator Bool-ish` | `explicit operator bool()` always |
| narrowing risk | braces: `int n{static_cast<int>(x)}` fails at compile time instead of truncating |

## Invariants and self-assignment
- Every public operation observes the invariant; only constructors and destructors may run without it.
- Assignment must survive self-assignment: copy-and-swap handles it for free; for move assignment, check `this == &other` or use `std::exchange` carefully.
- A fallible constructor throws or returns `std::expected<T, E>` from a factory → cpp-error-handling; never construct-then-init with a validity flag.
- Keep `swap` free of allocation: swap pointers and sizes, never element-wise copy.

## Rules
- Never declare a destructor, copy, or move "just in case"; each user-declared special member suppresses generated ones — that is a design decision, not boilerplate.
- Never leave a moved-from object whose destructor is unsafe; moved-from means valid, destructible, and empty.
- Never write a move operation that can allocate: moves are `noexcept` or the standard containers will copy instead.
- Never allow implicit narrowing through constructor calls in new code; braces are the default.
- Prefer aggregates and `= default` special members over hand-written ones; measure before optimizing copy paths → cpp-benchmarking.
- Never define `operator==` and `operator<` over different member sets; comparisons must agree or the type breaks sorted containers.

## Done when
- Every new type declares either zero special members or a complete rule-of-five set; grep finds no lone destructor or lone copy assignment.
- A test exercises copy, move, self-move-assign, self-assign, and destruction of each type and passes under ASan and UBSan.
- All single-argument constructors are `explicit` or carry a comment naming the intentional conversion.
- Moved-from objects are observably empty (size zero, null handle) in tests.
- Comparison operators are consistent: a test sorts a vector and checks `==`, `<`, and `<=>` agree on the same member tuple.
