---
name: python-code-quality
description: Use when configuring formatting, linting, and local quality gates. Covers ruff/black configuration, pre-commit hooks, docstring linters, baseline rule sets. Not for pipelines that run these tools (see python-ci-cd), type-hint content (see python-type-annotations), test design (see python-unit-testing).
---

# Python Code Quality

## Scope
In: formatter and linter configuration, pre-commit hooks, docstring linting, baseline rule sets, local gate commands.
Out (see other skills): pipelines that run these tools → python-ci-cd; type-hint content and mypy/pyright config → python-type-annotations; test structure and coverage policy → python-unit-testing.

## Workflow
1. **Detect existing tooling first.** If the project already configures black, flake8, isort, or another tool, extend that setup — never migrate formatters or linters unless explicitly asked.
2. **Choose the formatter** (see table below). Default for new projects: `ruff format`. Record the choice in the README so contributors do not guess.
3. **Configure lint + format in `pyproject.toml`** using the baseline rule set below. Add per-file ignores with a comment; never blanket-disable a rule family project-wide without a recorded reason.
4. **Add docstring linting** as part of the linter config (ruff's `D` rules) or a standalone pydocstyle hook. Start with a pragmatic subset and expand; missing-docstring rules apply to public API, not tests.
5. **Install pre-commit hooks** so the exact local commands match what CI will run:
   ```bash
   uv add --group dev pre-commit
   uv run pre-commit autoupdate
   ```
   Write `.pre-commit-config.yaml` (example below), then `pre-commit install`.
6. **Run the full gate once over the whole repo** as a separate formatting commit, never mixed into feature work:
   ```bash
   uv run ruff check --fix . && uv run ruff format .
   uv run pre-commit run --all-files
   ```
7. **Verify**: `ruff check .` and `ruff format --check .` exit 0 on a clean tree, and `pre-commit run --all-files` is green.

## Tool choice
| Situation | Formatter | Linter |
|---|---|---|
| New project (default) | `ruff format` | `ruff check` |
| Project already uses black | keep black (ruff format is drop-in later, only if asked) | `ruff check` can still replace flake8+isort |
| Corporate mandate names a tool | follow the mandate; configure it in `pyproject.toml` | same |

## Baseline configuration
```toml
# pyproject.toml
[tool.ruff]
target-version = "py312"
line-length = 88

[tool.ruff.lint]
select = ["E", "F", "W", "I", "UP", "B", "SIM", "D", "RUF"]
ignore = ["D203", "D213"]          # pick one docstring-spacing style, not both

[tool.ruff.lint.per-file-ignores]
"tests/*" = ["D1"]                 # no missing-docstring rules in tests
```
`target-version` must match the project's pinned Python version (see python-project-setup).

## Pre-commit hooks
```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.8.0
    hooks:
      - id: ruff
        args: [--fix]
      - id: ruff-format
```
Add project-specific hooks (secrets scanning, trailing whitespace) here, not in CI only.

## Rules
- One formatter and one linter per project; configured only in `pyproject.toml`, never in editor-local settings alone.
- Never mix formatters (e.g., black + ruff format on the same tree).
- Every `# noqa` carries its rule code and a reason: `# noqa: B008  # FastAPI dependency idiom`.
- Formatting-only changes are separate commits from behavior changes.
- The local gate (pre-commit or the two ruff commands) must be identical to what CI invokes.

## Done when
- `ruff check .` and `ruff format --check .` pass on a clean tree.
- `pre-commit run --all-files` exits 0 and hooks are installed in `.git/hooks`.
- No blanket rule disables remain without a recorded reason; every `# noqa` has a code and justification.
- README states the formatter, linter, and the one command to run the gate.
