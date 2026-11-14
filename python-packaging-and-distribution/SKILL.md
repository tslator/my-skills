---
name: python-packaging-and-distribution
description: Use when building or publishing reusable packages and applications. Covers build backends, wheels and sdists, entry points, versioning, PyPI and private-index publishing, single-file app distribution. Not for development dependency installation (see python-dependency-management), release automation (see python-ci-cd), runtime environments (see python-deployment). C-level extension modules are out of scope for v1.
---

# Python Packaging and Distribution

## Scope
In: build backend selection, wheel/sdist builds, console-script entry points, versioning policy, PyPI and private-index publishing, distributing apps to end users.
Out (see other skills): installing dev dependencies → python-dependency-management; automating releases in pipelines → python-ci-cd; containers and runtime environments → python-deployment; C extension modules — out of scope for v1.

## Workflow
1. **Pick the distribution type first** (table below) — it decides everything else. A library for public PyPI and an internal CLI app have different versioning, locking, and publish rules.
2. **Choose the build backend.** Default: `hatchling` (or `uv_build` when the project is uv-native). Keep setuptools/flit only if already configured — never migrate a working backend unasked.
3. **Use src-layout** for anything published. It forces tests to run against the installed package, not the source tree, which is what consumers get.
4. **Complete `[project]` metadata**: name, version, `requires-python` matching the pin (see python-project-setup), SPDX `license`, `classifiers`, `urls`. Incomplete metadata is a failed release, not a TODO.
5. **Expose CLIs via `[project.scripts]`** — the user-facing entry is `mytool`, never `python -m mypkg`.
6. **Version in one place**: the `version` field in `pyproject.toml`, or single-source `attr:` from `__version__` — never both. Follow SemVer; a published version is immutable, so pre-releases (`1.2.0rc1`) are how you test.
7. **Build, check, publish** (sequence below). Publish to TestPyPI first, then PyPI or the private index (index config lives in python-dependency-management). Prefer **trusted publishing (OIDC)** over API tokens.
8. **Verify**: create a fresh venv, `pip install dist/*.whl`, run the console script and one smoke command.

## Distribution types
| Goal | Path |
|---|---|
| Library on PyPI | wheel + sdist, src-layout, loose bounds |
| Internal package (private index) | same, plus index config; lock file committed |
| CLI used by developers | `[project.scripts]` + `uv tool install` / `pipx` |
| Trivial single-file tool | zipapp (`python -m zipapp`) — only if zero deps |
| App for end users | container or installer → python-deployment |

## Metadata and build
```toml
# pyproject.toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "mypkg"
version = "0.3.0"
requires-python = ">=3.12"
license = "MIT"
classifiers = ["Programming Language :: Python :: 3"]

[project.scripts]
mytool = "mypkg.cli:main"
```

## Publish sequence
```bash
uv build                     # wheel + sdist into dist/
twine check dist/*           # metadata renders; fail the release if not
twine upload -r testpypi dist/*   # smoke-test on TestPyPI first
twine upload dist/*          # PyPI (or -r internal for a private index)
```

## Rules
- Never publish from a dirty tree or an untagged commit; the release change bumps the version first.
- Never reuse a published version number; yank (`yank` in the simple index) and bump instead.
- Publish both wheel and sdist; wheel-only uploads break source installs downstream.
- Trusted publishing (OIDC) is the default credential; API tokens only where OIDC is unavailable, and never stored in the repo (see python-application-security).
- Version lives in exactly one declared place.

## Done when
- `uv build` produces a wheel and sdist; `twine check dist/*` passes.
- The wheel installs into a clean venv and the console script runs a smoke command.
- Publish path (TestPyPI→PyPI or private index) is documented and credential method is OIDC or a recorded exception.
- Version appears in exactly one source of truth and matches the release tag.
