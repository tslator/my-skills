---
name: python-design-patterns
description: Use when choosing structural approaches for constructing and coordinating components. Covers factory/registry, dependency injection, strategy/observer, and when not to use a pattern. Not for concurrency architecture (see python-async-programming), in-process event systems (see python-messaging-and-events for cross-service events).
---

# Python Design Patterns

## Scope
In: construction and coordination approaches — factory/registry, dependency injection, strategy, observer — and the decision of when plain Python beats a pattern.
Out (see other skills): concurrency architecture → python-async-programming; cross-service events → python-messaging-and-events; module/package boundary design → python-code-organization.

## Workflow
1. **Try the plainest Python first**: module-level functions, a dict of callables, dataclasses, `functools.singledispatch`. A pattern must replace a concrete pain you have today — never buy hypothetical flexibility.
2. **Name the axis of variation** before choosing: is what varies *construction* (factory), *behavior selection* (strategy), *notification* (observer), or *wiring* (DI)? If you cannot name it, no pattern is warranted.
3. **Factory/registry** when N product types are chosen by a runtime key. A module-level dict of callables is usually the whole pattern; use a class-based factory only when construction is heavy or shares steps.
4. **Dependency injection** by constructor/function parameters, assembled in one composition root. No DI framework below roughly ten services — `__init__` parameters are already a container.
5. **Strategy** as plain functions passed as arguments, or `singledispatch` when dispatch is on argument type. A Strategy class hierarchy only when strategies carry configuration or state.
6. **Observer** as a list of callables on the subject for simple cases; `blinker` signals when many unrelated senders/receivers appear. In-process only — cross-service events go to python-messaging-and-events.
7. **Singleton** means a module-level instance (`settings = load_settings()`). Never `__new__`/metaclass singleton machinery.
8. **Verify with the removal test**: delete the pattern in your head — if what remains is an `if/elif` chain over types or duplicated construction, the pattern earns its place; if nothing gets worse, remove it.

## Pattern selection
| Pain point today | Plain-Python answer | Promote to formal pattern when |
|---|---|---|
| `if/elif` on a type key to build things | dict of callables (registry) | construction shares steps → factory class |
| `if/elif` on a type key to behave | `singledispatch` or function param | strategies need state/config → class hierarchy |
| constructor news its own collaborators | parameter + composition root | >~10 services or conditional graphs → container |
| many-to-many in-process notifications | callback list | unrelated senders/receivers → blinker |

## Python shortcuts
```python
# registry — usually the entire "factory pattern"
PARSERS: dict[str, Callable[[str], Report]] = {"csv": parse_csv, "json": parse_json}

# module-as-singleton
settings = load_settings()          # import it; do not instantiate a Singleton class

# composition root — the one place wiring happens (main.py / app factory)
def build_app() -> App:
    settings = load_settings()
    repo = PostgresRepo(settings.db)
    return App(PricingService(repo))
```

## Anti-patterns
- AbstractFactory-of-factories to support a second product family nobody has.
- A DI framework in a script or a five-module app.
- A global mutable event bus used to avoid naming real dependencies.
- `__new__`/metaclass singletons; adapters that only forward calls unchanged.

## Rules
- Understand the problem before the pattern: the concepts, relationships, and axis of variation must be written down (design doc or ticket) before any pattern is chosen — patterns are phase two, not a starting vocabulary.
- Every pattern introduced must name the current pain point it removes, in the change description.
- Add at most one level of indirection per problem; two levels require review.
- Prefer functions and dataclasses over class hierarchies when both fit.
- Registries and singletons are module-level and explicit; no runtime-mutated global registries outside the composition root.
- Code must remain testable without instantiating the pattern's scaffolding (plain callables stay callable).

## Done when
- Each pattern in the diff traces to a named variation axis and passes the removal test.
- No DI framework present unless the service count justifies it (recorded where).
- Registries are explicit module-level dicts; singletons are module-level instances.
- No `__new__`/metaclass singleton or forwarding-only adapter code in the change.
