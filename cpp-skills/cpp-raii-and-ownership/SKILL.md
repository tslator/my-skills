---
name: cpp-raii-and-ownership
description: Use when making cleanup deterministic and ownership explicit in C++ code. Covers smart pointer selection and cost, unique versus shared ownership graphs, reference and span lifetimes, custom deleters, lifetime contracts and dangling prevention. Not for raw allocation and alignment (see cpp-memory-and-allocation), OS resource handle wrapping on Linux (see cpp-posix-resource-wrappers), value-semantics design (see cpp-value-semantics-and-initialization).
---

# C++ RAII and Ownership

## Scope
In: encoding ownership in types so destruction order is the cleanup plan, choosing among `unique_ptr`, `shared_ptr`, `weak_ptr`, raw references and `std::span`, paying for polymorphic allocation correctly, custom deleters, and stating lifetime contracts on non-owning parameters and returns.
Out (see other skills): `new`/`delete`, aligned allocation, allocator strategy → cpp-memory-and-allocation, wrapping file descriptors and POSIX handles → cpp-posix-resource-wrappers, copy/move design of value types → cpp-value-semantics-and-initialization, template constraints → cpp-templates-and-concepts, error channels from fallible factories → cpp-error-handling.

## Workflow
1. **Name the owner before the type**: for every resource ask "who destroys it, and when?" If the answer is "the enclosing object at scope exit", the resource is a direct member and needs no pointer at all — plain members destroy in reverse declaration order.
2. **Pick the pointer by ownership graph**, not habit: single owner → `std::unique_ptr`; genuinely shared, indeterminate-lifetime ownership → `std::shared_ptr`; break cycles and cache optional references → `std::weak_ptr`; no ownership, caller guarantees liveness → reference or `std::span`. Use the selection table.
3. **Prefer stack and by-value**: before any heap allocation, ask whether the object fits on the stack or can be a member. Every `make_unique` is a decision that outlived its reason in most codebases.
4. **Construct with `make_unique`/`make_shared`** — never `T* p = new T` passed to a smart pointer, which reintroduces exception-ordering hazards. A factory returning `unique_ptr` is the only accepted raw-`new` site.
5. **Choose the deleter at the type**: custom deleters change the pointer's type and size. If the deleter is known at compile time (mutex unlock, `fclose`-style API), wrap it in a small RAII class instead of a `unique_ptr` with a function deleter; use `unique_ptr<T, D>` only when the deleter varies per instance.
6. **State non-owning contracts in the signature**: references and pointers never null unless documented; spans and `string_view` parameters borrow — annotate the required lifetime in the doc comment and keep the borrow shorter than the call. At C++20+, add `[[lifetime]]` attributes where the compiler supports them (Clang implements them; GCC does not yet).
7. **Destroy in dependency order**: members that reference other members are declared after them; a graph node holding `weak_ptr` parents and `unique_ptr` children destroys children safely. Never store a raw pointer to an object that other owners can destroy independently.
8. **Verify**: the tree builds and tests pass with ASan; grep shows no owning raw `new` outside factories; every `weak_ptr` use is paired with a `lock()` that handles expiry.

## Pointer selection
| Need | Type | Cost and caveats |
|---|---|---|
| Sole ownership, polymorphic member | `std::unique_ptr<Base>` | zero overhead over raw pointer; heap allocation per object |
| Sole ownership, known type | value or `std::unique_ptr<T>` | prefer the value; the pointer only when reseating or pimpl → cpp-api-and-library-design |
| Shared, indeterminate lifetime | `std::shared_ptr<T>` | two words, atomic refcount; `make_shared` merges control block and object into one allocation |
| Observer into shared graph | `std::weak_ptr<T>` | `lock()` or `expired()`; the only safe cache of a possibly-dead owner |
| Borrow, non-null, single object | `T&` / `const T&` | no lifetime enforcement by the compiler — contract in docs |
| Borrow, sequence | `std::span<T>` (C++20) | two words, never null-check a span; empty is a valid state |
| Nullable optional borrow | `std::optional<std::reference_wrapper<T>>` or pointer | prefer `optional<T&>`-free designs: a pointer parameter says "may be absent" |

## Cost facts that drive the choice
| Fact | Consequence |
|---|---|
| `shared_ptr` copy is an atomic increment; destruction an atomic decrement | passing shared pointers by value in hot loops is measurable → cpp-benchmarking |
| `make_shared` allocates object + control block together | `weak_ptr` keeps the whole object's memory alive after the last `shared_ptr` dies — a problem for large objects |
| `unique_ptr` with stateless deleter is one word | with a `std::function` deleter it grows and may allocate — use a named functor type |
| `enable_shared_from_this` requires the first owner to be a `shared_ptr` | constructing on the stack then taking a `shared_ptr` to a member is undefined → guard with a factory |

## Custom deleters and wrappers
```cpp
// Compile-time deleter: wrap, don't configure a smart pointer.
struct DirCloser { int operator()(DIR* d) const { return closedir(d); } };
using DirPtr = std::unique_ptr<DIR, DirCloser>;

// Per-instance deleter (arena-backed pool) — the legitimate varying-deleter case.
struct ArenaDeleter { Arena* a; void operator()(void* p) const { a->dealloc(p); } };
using ArenaPtr = std::unique_ptr<Widget, ArenaDeleter>;
```
- Never attach a deleter that can throw to a destructor path; deleters run during unwinding → cpp-error-handling.
- OS handles on Linux (fd, `mmap` regions, sockets) get dedicated wrapper classes, not `unique_ptr<int, ...>` → cpp-posix-resource-wrappers.

## Lifetime contracts
- A function returning a reference or span must document what it must outlive the return; the default contract is "the object it was called on".
- Store pointers to objects you do not own only when the owner is guaranteed to outlive the store by construction order (dependency injection at startup); say so at the member declaration.
- Never capture `this` in a callback that outlives the current call without either `weak_ptr::lock()` or a documented cancellation-before-destruction contract → cpp-concurrency-and-coroutines for async cases.
- `std::span` parameters: pass by value, never store a span beyond the call, and never build one from a temporary.

## Rules
- Never own with a raw pointer; `unique_ptr` is the default owner and `shared_ptr` requires a stated reason for shared ownership.
- Never pass a smart pointer to give ownership unless the parameter's type is the pointer itself; take `unique_ptr` by value to sink, `T&`/`T*` to borrow.
- Never keep a raw pointer or reference member to an object another component can destroy; use `weak_ptr` or a documented liveness contract.
- Never use `shared_ptr` to fix a lifetime bug you do not understand; find the real owner first.
- Prefer direct members and stack objects over any heap allocation; measure before reaching for pooling → cpp-memory-and-allocation.
- Never write a custom deleter whose work can fail silently; cleanup failures are errors and need a channel → cpp-error-handling.

## Done when
- Every resource in the reviewed code has a named owner visible in its type: member, `unique_ptr`, or documented shared owner.
- Grep for owning `new` finds matches only inside factory functions; no `shared_ptr<T>(new T)` remains (use `make_shared`).
- Every `weak_ptr` is consumed via `lock()` with expiry handled; no `expired()`-then-`use` races.
- Non-owning reference/span parameters carry a documented lifetime contract or a `[[lifetime]]` attribute where the toolchain supports it.
- ASan-clean tests construct, mutate, and destroy each owning type, including the paths that throw mid-construction.
