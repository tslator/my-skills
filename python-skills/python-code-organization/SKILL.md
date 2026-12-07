---
name: python-code-organization
description: Use when structuring modules, packages, imports, and public interfaces. Covers module boundaries, package layering, import rules, __all__ and public API surface, circular-import fixes. Not for project scaffolding and layout (see python-project-setup), idioms within a module (see python-language-practices).
---

# Python Code Organization

## Scope
In: module and package boundaries, dependency layering, import discipline, public API surface (`__all__`), circular-import diagnosis and fixes.
Out (see other skills): repo scaffolding and src-layout choice → python-project-setup; in-module idioms and stdlib usage → python-language-practices; structural pattern choice → python-design-patterns.

## Workflow
1. **Draw boundaries around what changes together.** Prefer feature packages (`pricing/`, `ingest/`) over technical layer folders (`utils/`, `helpers/`, `managers/`). Every module must pass the one-sentence test: if you cannot state its responsibility in one sentence without "and", split it.
2. **Define the allowed dependency direction** (e.g. `api → services → domain`, with `domain` importing nothing outward) and **enforce it mechanically** with an import-linter contract — layering that lives only in a README is not layering.
3. **Declare each package's public surface** in its `__init__.py` via re-exports + `__all__`. Consumers import the package (`from mypkg.pricing import discount`), never internal modules (`from mypkg.pricing._calc import ...`).
4. **Apply import rules:** absolute imports; imports at module top; type-only imports under `if TYPE_CHECKING:` (see python-type-annotations); wildcard imports only inside `__init__.py` re-exports.
5. **Treat a circular import as a layering bug, not a syntax problem.** Fix using the table below, in order; never adopt `import` -inside-function as the first option.
6. **Verify**: import-linter contracts pass, and grep for cross-package imports of private modules (`from mypkg.<pkg>._`) returns nothing.

## Circular-import fixes
| Cause | Fix |
|---|---|
| Two modules share a symbol | move the symbol down to a lower layer both can import |
| One module does two jobs | split the module along the responsibility seam |
| Lower layer needs upper-layer behavior | invert: accept a `Protocol` or callable parameter |
| Import needed only for typing | `if TYPE_CHECKING:` block |
| None of the above | function-local import with a `# circular:` comment — record a follow-up |

## Layering contract example
```toml
# pyproject.toml — import-linter
[tool.importlinter]
root_package = "mypkg"

[[tool.importlinter.contracts]]
name = "Layered architecture"
type = "layers"
layers = ["mypkg.api", "mypkg.services", "mypkg.domain"]
```

## Public surface pattern
```python
# mypkg/pricing/__init__.py
from mypkg.pricing.calc import discount, total
__all__ = ["discount", "total"]
```
Everything not re-exported is private by convention: name it with a leading `_`.

## Failure modes
- **Utils drift:** a `utils` module accretes unrelated functions until every package imports it. Each function moves to the package that owns its concept.
- **TYPE_CHECKING masking a cycle:** the typing-only import hides a real runtime cycle that appears later. Keep layering contracts running at runtime too.
- **Heavy `__init__`:** a package's `__init__` imports optional dependencies, so importing any submodule pays their cost. Keep re-exports light or lazy.
- **Premature split:** a package is split into three before it has two change reasons. Keep it together until the seam is visible in the change history.

## Decision rule: split a package
Split when a package has two concepts that change for different reasons and are imported by different callers. A shared dependency alone is not a reason to split.

## Size and shape heuristics
Apply these when deciding what a module or class should look like:
- **Functions over classes.** Functional code is simpler than object-oriented code, and Python supports it well. Reach for a class when you need an object representation of data, or when functions keep passing the same bundle of arguments around — that bundle is the class.
- **Keep things small and simple.** Applies to modules, functions, methods, and the number of instance variables in a class. Small units are easier to read and easier to test.
- **Separate creating a thing from using it.** Don't construct an object inside a function and immediately call methods on it; create it outside and pass it in as an argument. Construction-time dependencies become visible and replaceable (wiring patterns → python-design-patterns).
- **Use abstraction at boundaries.** Depend on a `Protocol` (or an ABC when shared implementation is needed) instead of a concrete collaborator; removing a dependency removes the chance of breaking things when either side changes.
- **The best refactoring is removing code.** Before adding a module, class, or parameter, check whether deleting the concept solves the problem instead.

## Rules
- No import cycles between top-level packages — a cycle means a boundary is wrong.
- Never import another package's private module (`_`-prefixed) or anything not in its `__all__`.
- New shared code lives in the package that owns the concept; a new `utils`/`common` module requires a stated justification on the change.
- Published packages declare `__all__` for every public module; internal packages declare it at package level at minimum.
- A module's imports may only point at its own package, lower layers, or declared peer APIs.
- Never construct a collaborator inside a function that uses it; accept it as an argument so callers and tests control the instance.

## Done when
- import-linter (or equivalent) contracts pass and run in the local gate (see python-code-quality).
- Every top-level package declares `__all__`; grep finds no cross-package private-module imports.
- No cycles remain between top-level packages (verified by the linter, not by eye).
- Each package README or docstring states its one-sentence responsibility and allowed dependencies.
