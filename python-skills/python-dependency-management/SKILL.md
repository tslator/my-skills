---
name: python-dependency-management
description: Use when declaring, installing, locking, updating, or isolating project dependencies. Covers pyproject dependency declarations, lock files, dependency groups, upgrade and audit workflows, private indexes. Not for initial scaffolding (see python-project-setup), publishing your package's dependencies (see python-packaging-and-distribution), pipeline caching (see python-ci-cd).
---

# Python Dependency Management

## Scope
In: runtime and dev dependency declarations, lock files, dependency groups, install/upgrade/audit workflows, private indexes.
Out (see other skills): project scaffolding and venv creation → python-project-setup; declaring dependencies of a published package → python-packaging-and-distribution; pipeline dependency caching → python-ci-cd.

## Workflow
1. **Identify the toolchain.** `uv` (lock file `uv.lock`) is the default for new projects. If the project already uses poetry, pipenv, pdm, or pip + requirements files, stay on that toolchain — never migrate unless explicitly asked.
2. **Declare dependencies in `pyproject.toml`** — the single source of truth:
   - `[project.dependencies]` for runtime requirements.
   - `[dependency-groups]` for non-runtime sets: `dev`, `docs`, `typing`, etc.
   - Never add a dependency without a code change that needs it; remove unused ones in the same change.
3. **Choose a version specifier** (see table below). Prefer the loosest bound that is known to work.
4. **Lock and install:**
   ```bash
   uv lock                      # resolve and write uv.lock
   uv sync                      # install exactly the lock into .venv
   uv add httpx                 # add runtime dependency + update lock
   uv add --group dev pytest    # add to a dependency group
   uv lock --upgrade-package httpx   # bump one package
   uv lock --upgrade            # bump everything
   ```
   Fallback without `uv`: `pip install -e .` plus a pinned `requirements.txt` regenerated with `pip freeze` — record the pinning method in the README so it is repeatable.
5. **Commit the lock file for applications, CLIs, and services.** For libraries intended for PyPI, lock files are optional (consumers resolve their own graph); commit one anyway if CI tests against it.
6. **Audit** after adding or upgrading: `pip-audit` (or the toolchain's equivalent). Resolve findings or record an explicit ignore with a reason.
7. **Verify**: delete `.venv`, re-sync from the lock, and run the test suite.

## Version specifiers
| Context | Pattern | Example |
|---|---|---|
| Library runtime dep | `>=lower,<major_next` | `httpx >=0.27,<1.0` |
| Application dep | pin via lock file; specifier `>=x.y` | `fastapi >=0.115` |
| Known-broken range | exclude explicitly | `numpy >=1.26,!=1.26.0,<3` |
| Pre-release | only with an exact pin | `foo ==2.0.0rc1` |

## Private indexes
Configure per-project, never globally:
```toml
[[tool.uv.index]]
name = "internal"
url = "https://pypi.example.com/simple"
```
Credentials come from the environment or keyring — never from `pyproject.toml` or the lock file.

## Third-party evaluation
Adding a third-party library is a design decision — record one line per criterion before it enters `pyproject.toml`:
| Criterion | What to check |
|---|---|
| Need | Can stdlib or an existing dependency already do this? (prefer no new dep) |
| Maintenance | recent release cadence, open-issue triage, bus factor (single unmaintained author is a risk) |
| License | compatible with the project's distribution model |
| Footprint | transitive dependency count and native-extension weight |
| Fit | API matches your usage; you won't need to fight it or fork it |
| Trust | name checked against typosquats, known CVE history, responsive maintainers (see python-application-security) |
Prefer boring, widely-used libraries over clever ones; a third-party dependency is scope you no longer control.

## Rules
- One toolchain and one lock file per project. Never mix (e.g., poetry lock + requirements.txt).
- Never hand-edit a lock file; regenerate it.
- Never commit credentials; private index auth lives in env vars or keyring.
- Upgrades are a separate change from feature work: one package or one batch, lock diff reviewed, tests green.
- Dev-only tools go in `[dependency-groups]`, not `[project.dependencies]`.

## Done when
- All imports resolve from declared dependencies; no unused entries remain.
- A fresh `uv sync` (or documented fallback) from the lock reproduces the environment and tests pass.
- Lock file committed or its omission deliberately justified (library).
- Audit reports no unresolved findings.
