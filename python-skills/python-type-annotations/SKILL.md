---
name: python-type-annotations
description: Use when adding and maintaining type hints and static type checking. Covers annotations, generics, protocols, strict mypy/pyright configuration, gradually typing existing code. Not for runtime input validation (see python-application-security), non-typing lint rules (see python-code-quality).
---

# Python Type Annotations

## Scope
In: type hints, generics, protocols and structural typing, type checker selection and strict configuration, gradual typing strategy for existing code.
Out (see other skills): runtime input validation → python-application-security; non-typing lint rules and formatter config → python-code-quality; wire-format schemas (JSON/CSV payloads) → python-data-serialization.

## Workflow
1. **Detect the existing checker.** If the project already runs mypy or pyright, stay on it — never run both on one repo. No checker yet: default to **mypy** (pyright when the team is VS Code-first or needs it transitively).
2. **Configure in `pyproject.toml`** at the strictness level the codebase can hold today (see the ladder below). For new projects start at full strict.
3. **Type new code fully from day one** — strictness is enforced by config (`disallow_untyped_defs`), not by discipline.
4. **Type existing code gradually**, in this order: modules with the most recent churn first, then public API surfaces, then the rest. When a module becomes clean, add a per-module strict override; never lower the global level to accommodate one file.
5. **Choose the right construct:**
   - `Protocol` for structural interfaces (duck typing with checks); plain ABC when you need shared implementation.
   - `TypedDict` for dict-shaped data; `dataclass` when fields have defaults or methods.
   - `Generic`/`TypeVar` for reusable containers; `ParamSpec` only for decorators that must preserve signatures.
6. **Handle untyped third-party libs** with per-module `ignore_missing_imports` overrides — install stubs (`types-*`) when available instead.
7. **Verify**: the checker exits 0 at the declared strictness, and the same command runs in CI (see python-ci-cd).

## Strictness ladder
| Level | Config | Use when |
|---|---|---|
| Off | no checker | never by choice |
| Basic | defaults + `check_untyped_defs = true` | legacy code being onboarded |
| Partial | strict + per-module `disallow_untyped_defs = false` | mid-migration; clean modules move up |
| Full strict | `strict = true` globally | new projects and completed migrations |

## Configuration
```toml
# pyproject.toml
[tool.mypy]
python_version = "3.12"        # match the pinned version (see python-project-setup)
strict = true

[[tool.mypy.overrides]]
module = "legacy.*"
disallow_untyped_defs = false  # remove each override as the module is typed

[[tool.mypy.overrides]]
module = ["untyped_lib.*"]
ignore_missing_imports = true  # one entry per library, with a reason
```

## Modern annotation cheatsheet
| Need | Use | Avoid |
|---|---|---|
| Collections | `list[str]`, `dict[str, int]` | `typing.List`, `typing.Dict` |
| Optional value | `str \| None` | `Optional[str]` (py3.10+) |
| Self-returning method | `Self` | `TypeVar` bound to the class |
| Import for types only | `if TYPE_CHECKING:` block | runtime import causing cycles |
| Backported features | `typing_extensions.Self` etc. | conditional imports per version |

## Rules
- Never introduce `Any` to silence an error; if unavoidable, use `# type: ignore[<code>]` with a reason comment.
- Never blanket-disable `ignore_missing_imports` globally; one scoped override per library.
- Type-only imports go under `if TYPE_CHECKING:`; `typing_extensions` only when the pinned Python version lacks the feature.
- Checker configuration lives in `pyproject.toml` — one checker per project.
- Annotations describe, never validate: runtime checks belong to python-application-security.

## Done when
- The checker passes at the project's declared strictness level with zero errors.
- Every `# type: ignore` carries a rule code and reason; no global `ignore_missing_imports`.
- New code cannot merge untyped (config enforces `disallow_untyped_defs` outside explicit legacy overrides).
- The checker command is documented and identical to what CI invokes.
