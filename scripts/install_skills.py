#!/usr/bin/env python3
"""Install skill folders into a global or project OpenCode skills root.

This is the installer skeleton: path resolution and diagnostics are real,
the actual install command arrives in a later bead.

Location resolution (must match real OpenCode V2 behavior):

- global skills root: `--home <dir>` wins (root becomes
  `<dir>/.config/opencode/skills`), else `$XDG_CONFIG_HOME/opencode/skills`
  when XDG_CONFIG_HOME is set and absolute, else `$HOME/.config/opencode/skills`;
- project root: `--project <dir>` wins, else the current working directory;
  the project skills root is `<project-root>/.opencode/skills`;
- lockfile: always `<install-root>/.installed-skills.lock.json`, derived
  from the resolved install root, never hardcoded to `~`.

Use `--resolve-paths` to print the resolved global root, project root, and
lockfile path and exit 0 without installing anything. Pass `--scope
project` to treat the project root as the install root (lockfile included).
"""

import argparse
import os
import sys
from pathlib import Path

LOCKFILE_NAME = ".installed-skills.lock.json"


def resolve_global_root(home: str | None) -> Path:
    """Resolve the global skills root the way OpenCode V2 does."""
    if home:
        return Path(home).expanduser().resolve() / ".config" / "opencode" / "skills"
    xdg = os.environ.get("XDG_CONFIG_HOME", "")
    if xdg and Path(xdg).is_absolute():
        return Path(xdg).resolve() / "opencode" / "skills"
    return Path.home() / ".config" / "opencode" / "skills"


def resolve_project_root(project: str | None) -> Path:
    return Path(project).expanduser().resolve() if project else Path.cwd().resolve()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--home", metavar="DIR", help="fake home root for global installs")
    parser.add_argument("--project", metavar="DIR", help="consumer project root (default: cwd)")
    parser.add_argument(
        "--scope",
        choices=["global", "project"],
        default="global",
        help="which root is the install root (default: global)",
    )
    parser.add_argument(
        "--resolve-paths",
        action="store_true",
        help="print resolved paths and exit 0 without installing",
    )
    args = parser.parse_args()

    global_root = resolve_global_root(args.home)
    project_root = resolve_project_root(args.project)
    project_skills_root = project_root / ".opencode" / "skills"
    install_root = project_skills_root if args.scope == "project" else global_root
    lockfile = install_root / LOCKFILE_NAME

    if args.resolve_paths:
        print(f"global root: {global_root}")
        print(f"project root: {project_root}")
        print(f"install root: {install_root}")
        print(f"lockfile: {lockfile}")
        return 0

    print("no skills given: this skeleton only resolves paths for now", file=sys.stderr)
    print("use --resolve-paths to inspect resolution", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
