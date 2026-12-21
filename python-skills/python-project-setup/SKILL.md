---
name: python-project-setup
description: Use when establishing or restructuring a CPython project's layout and local environment. Covers directory layout, pyproject.toml metadata, Python version pinning, and virtual environment setup. Not for a complete new-project bootstrap (see python-new-project), dependency declaration/upgrades/lock files (see python-dependency-management), packaging or publishing (see python-packaging-and-distribution), CI setup (see python-ci-cd), or MicroPython device firmware/deployment workflow (see python-micropython-device-workflow).
---

# Python Project Setup

## Scope
In: layout, `pyproject.toml` metadata, Python version pinning, virtual environment, baseline tooling config.
Out (see other skills): lock files, dev-group contents, dependency upgrades → python-dependency-management; building/publishing artifacts → python-packaging-and-distribution; pipelines → python-ci-cd; runtime environments → python-deployment; MicroPython firmware/device deployment → python-micropython-device-workflow.

## Workflow
1. **Clarify the project type**: library, application, CLI, service, or
   MicroPython device. For a MicroPython device, retain host-tooling concerns
   only as applicable and route firmware/deployment to
   python-micropython-device-workflow. Ask only if the type cannot be inferred.
2. **Choose the Python version**
   - Default to the newest stable release supported by the project's key dependencies and target runtime.
   - Prefer a version still receiving security fixes. Never target an end-of-life version.
   - Pin it in `.python-version` (a uv/pyenv convention; skip if the project uses another version manager) and set `requires-python` in `pyproject.toml`.
3. **Create the layout** (see below).
4. **Write `pyproject.toml`** as the single source of project metadata and tool config. Do not add `setup.py`, `setup.cfg`, or `requirements.txt` unless the project needs them.
5. **Create the virtual environment** in `.venv/` at the project root, using `uv` if available, otherwise `python -m venv`.
6. **Add baseline files**: `.gitignore`, `README.md`, `LICENSE` (if applicable). If the directory is not yet a git repository, run `git init` (default branch `main`).
7. **Verify**: activate the environment, run an import of the package, and run the test command.

## Layout

Library or application (`src` layout):
```text
project/
├── pyproject.toml
├── README.md
├── .python-version
├── .gitignore
├── src/
│   └── package_name/
│       ├── __init__.py
│       └── main.py
└── tests/
    └── test_main.py
```

- Use the `src/` layout for libraries and most applications. It prevents accidental imports of uncommitted code.
- Use snake_case package names. Project names may use hyphens.
- Add `__main__.py` or a `[project.scripts]` entry for runnable apps.
- Scripts or throwaway prototypes may use a single file with inline script metadata instead of a full project.
- Notebook-based or data-analysis projects need not force the `src` layout; see python-data-processing for layout guidance.

## Minimal `pyproject.toml`
```toml
[project]
name = "project-name"
version = "0.1.0"
description = "One-line description"
readme = "README.md"
requires-python = ">=X.Y"   # match the version chosen in step 2
dependencies = []

[dependency-groups]
dev = ["pytest"]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.pytest.ini_options]
testpaths = ["tests"]
```

## Environment commands
```bash
uv init --package project-name     # scaffold with src layout
uv venv --python 3.12              # create .venv
uv sync                            # install project and dev group
uv run pytest                      # run within the environment
```
Fallback without `uv`:
```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e . pytest
```

## Rules
- `uv` is this skill's default tool. For an existing project, keep its current toolchain (poetry, pipenv, pdm, plain pip) — never migrate tools unless explicitly asked.
- Exactly one virtual environment per project. Never install into the system Python.
- Never commit `.venv/`, `__pycache__/`, or build artifacts.
- Keep configuration for all tools in `pyproject.toml` where supported.
- Do not hard-code absolute paths or machine-specific settings.
- Prefer minimal setup. Add tools (linters, type checkers) only through their own skills.

## Done when
- A fresh clone can be set up with a documented command or two.
- The package imports and the test command passes.
- Python version is stated in both `.python-version` and `requires-python`.
