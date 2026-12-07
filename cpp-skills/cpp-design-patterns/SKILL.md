---
name: cpp-design-patterns
description: Use when choosing structural approaches for constructing and coordinating C++ components. Covers strategy, factory and registry, observer, type erasure, dependency injection, RAII wrappers as pattern infrastructure, and when plain functions beat a pattern. Not for inheritance hierarchy design (see cpp-object-oriented-design), concurrency structure (see cpp-concurrency-and-coroutines), layout-driven redesign (see cpp-data-oriented-design).
---

# C++ Design Patterns

## Scope
In: choosing and implementing structural approaches for constructing and coordinating components — strategy, factory plus registry, observer, type erasure, dependency injection, RAII wrappers as pattern infrastructure — and deciding when a plain function beats a pattern.
Out (see other skills): inheritance hierarchy and virtual-dispatch design → cpp-object-oriented-design, threading and coroutine structure → cpp-concurrency-and-coroutines, layout-driven redesign for throughput → cpp-data-oriented-design, public interface contracts and versioning → cpp-api-and-library-design, ownership and smart-pointer selection → cpp-raii-and-ownership, template constraints and concepts → cpp-templates-and-concepts, test doubles for seams → cpp-mocking-and-test-doubles.

## Workflow
1. **Name the variation axis before choosing a pattern.** Construction time decides the concrete type → factory; behavior swaps per call or per instance → strategy; one event, many listeners → observer; a concrete type must hide behind a value → type erasure; wiring collaborators for substitution → dependency injection. No axis that actually varies means no pattern: write a function.
2. **Escalate through the cheapest mechanism that works**: free function → function pointer or `std::function` parameter → lambda captured via a template parameter → virtual interface → full pattern with scaffolding. Stop at the first rung that satisfies the requirement.
3. **Strategy**: use when the algorithm swaps at runtime and call sites are not measured hot. If the choice is fixed at compile time, take a callable template parameter instead → cpp-templates-and-concepts. Never heap-allocate a strategy that fits in a pointer-sized lambda.
4. **Factory plus registry**: use when the concrete type is named at runtime (config key, plugin id) and adding a type must not edit the dispatcher. Prefer one explicit registration list over static-initializer self-registration; self-registration dies to linker dead-strip in static libraries.
5. **Observer**: hand out subscription handles that unsubscribe in their destructor; never let a subject hold raw observer pointers whose lifetime it cannot check. If you need exactly one listener, store a `std::function`, not an observer class.
6. **Type erasure**: use when callers want value semantics and no common base is acceptable (allocators, executors, small policies). If a shared base already exists or the hierarchy is being designed → cpp-object-oriented-design; if every call site can see the concrete type → cpp-templates-and-concepts.
7. **Dependency injection**: constructor injection of references or non-owning pointers to interfaces; one composition root wires everything; never a service locator or ambient global read from inside business logic.
8. **RAII wrappers as infrastructure**: locks, handles, and subscriptions are returned as move-only guard objects; the pattern's cleanup is its destructor, not a documented call → cpp-raii-and-ownership.
9. **Verify**: for each pattern in the change, the variation axis is written down (comment or design note), deleting the scaffolding would change observable behavior, and each seam has a test → cpp-unit-testing, cpp-mocking-and-test-doubles.

## Pattern selection
| Situation | Use | Do NOT use when |
|---|---|---|
| Algorithm fixed per type at compile time | template parameter / lambda | call sites must swap it at runtime |
| Algorithm swaps at runtime, cold path | strategy via `std::function` or interface reference | the loop is measured hot → cpp-data-oriented-design |
| Concrete type chosen by runtime key | factory + explicit registry | only one concrete type exists — construct it directly |
| One event, many listeners | observer with RAII subscription handles | exactly one listener — store a `std::function` |
| Polymorphic value, no common base acceptable | custom type erasure with small-buffer | a designed hierarchy exists → cpp-object-oriented-design |
| Wiring collaborators so tests can substitute them | constructor injection at one composition root | the "dependency" is a pure function — just call it |
| Acquire/release pairs inside a pattern | move-only RAII guard | a standard type already wraps the resource |

## Factory registry
```cpp
// Explicit registration: linker-safe, greppable, testable.
class ShapeFactory {
public:
    using Creator = std::function<std::unique_ptr<Shape>()>;
    void register_type(std::string_view id, Creator fn);       // error on duplicate id
    std::unique_ptr<Shape> create(std::string_view id) const;  // error contract → cpp-error-handling
private:
    std::unordered_map<std::string, Creator> creators_;
};
```
Registration happens in the composition root; an unknown id is an error, never a silent default; the factory returns `unique_ptr` so ownership transfers at the call site → cpp-raii-and-ownership.

## Type erasure versus the alternatives
| Mechanism | Call cost | Binary size | Lifetime risk |
|---|---|---|---|
| Template parameter | inlinable | grows per instantiation | none |
| `std::function` / function reference | one indirect call | fixed | dangling captures |
| Virtual interface | vtable lookup | fixed | slicing, base-class coupling |
| Custom type erasure | one indirect call + buffer check | fixed | heap fallback or failure if the small buffer is undersized |

Budget the small-buffer size from measured object sizes, not guesses; targets larger than the buffer allocate explicitly, never silently truncate.

## Observer lifetime
```cpp
class Subscription {   // move-only; destructor unsubscribes; idempotent
    // holds a slot handle into the subject's registry
};
[[nodiscard]] Subscription subscribe(Subject&, std::function<void(const Event&)>);
```
Notify over a snapshot of slots so erasing during notification cannot invalidate the loop. Cross-thread notification is a different problem → cpp-concurrency-and-coroutines.

## Rules
- Never add a pattern without a named variation axis; "the GoF book has it" is not a reason.
- Never use a service locator or ambient global to fetch dependencies; wire them at the composition root.
- Never store raw observer pointers; prefer subscription handles whose destructor unsubscribes.
- Never self-register factories through static initializers when the code may link statically; prefer an explicit registration function.
- Never pay `std::function` or virtual indirection in a loop measured hot; measure first → cpp-benchmarking, then redesign layout before adding pattern layers.
- Prefer the smallest mechanism on the escalation ladder; delete pattern scaffolding as soon as a simpler rung suffices.
- Prefer move-only guard objects for every acquire/release pair a pattern introduces.

## Done when
- Every pattern introduced has a written variation axis, and removing its scaffolding would observably change behavior.
- No service locator or global dependency registry is read outside the composition root.
- All observer subscriptions are RAII handles; a test destroys subject and observer in both orders with no dangling access under sanitizers → cpp-sanitizers-and-dynamic-analysis.
- The factory registry test covers unknown-id and duplicate-registration behavior, and no silent default construction path exists.
- Each type-erasure buffer has a documented size rationale plus a static_assert or test for oversized targets.
