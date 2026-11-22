#!/usr/bin/env python3
"""Validate the commands/ tree: layout, naming, frontmatter, placeholders.

The tree is the interface contract with opencode-container: `commands/` at
the repo root is linked as `/my-skills-commands/<name>`. This checks:

- `commands/` exists (bootstrap skips linking when absent);
- only `.md` files are present (non-`.md` files are invisible to OpenCode
  and attract README/asset clutter) and no `SKILL.md` (skill trees and the
  command tree are disjoint);
- no symlinks anywhere inside the tree (the directory itself arrives via
  one symlink; nested links add resolution ambiguity);
- every path segment is lowercase-hyphen (`team/audit.md` ->
  `/my-skills-commands/team/audit`; spaces and case break `/name` invocation);
- frontmatter parses and its keys are a subset of {description, agent,
  model, subagent}; `subagent` is a bool; `model` looks like
  `provider/model[#variant]`;
- warns (does not fail) when a body has no `$ARGUMENTS`/`$1` placeholder —
  args are then appended after a blank line, which is legal.

Exit code 0 means all checks pass.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMMANDS = ROOT / "commands"

ALLOWED_KEYS = {"description", "agent", "model", "subagent"}
SEGMENT_RE = re.compile(r"\A[a-z0-9]+(?:-[a-z0-9]+)*\Z")
MODEL_RE = re.compile(r"\A[^/]+/[^/#]+(?:#[^#]+)?\Z")


def parse_frontmatter(text: str) -> dict | None:
    m = re.match(r"\A---\n(.*?)\n---\n", text, re.DOTALL)
    if not m:
        return None
    fields = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.lstrip().startswith("#"):
            key, _, value = line.partition(":")
            fields[key.strip()] = value.strip()
    return fields


def check_file(path: Path, errors: list[str], warnings: list[str]) -> None:
    rel = path.relative_to(ROOT)

    if path.name == "SKILL.md":
        errors.append(
            f"{rel}: SKILL.md is forbidden in commands/ — skill trees and "
            "the command tree are disjoint"
        )
        return
    if path.suffix != ".md":
        errors.append(
            f"{rel}: only .md files are discovered as commands — move "
            "docs/assets elsewhere (e.g. docs/)"
        )
        return

    for segment in path.relative_to(COMMANDS).parts:
        if not SEGMENT_RE.match(segment.removesuffix(".md")):
            errors.append(
                f"{rel}: path segment '{segment}' is not lowercase-hyphen"
            )

    text = path.read_text()
    fm = parse_frontmatter(text)
    if fm is None:
        errors.append(f"{rel}: missing YAML frontmatter (--- block)")
        return

    for key in fm:
        if key not in ALLOWED_KEYS:
            errors.append(
                f"{rel}: frontmatter key '{key}' not allowed "
                f"(only {', '.join(sorted(ALLOWED_KEYS))})"
            )
    if "subagent" in fm and fm["subagent"].lower() not in {"true", "false"}:
        errors.append(f"{rel}: subagent must be true or false")
    if "model" in fm and not MODEL_RE.match(fm["model"]):
        errors.append(
            f"{rel}: model '{fm['model']}' must look like "
            "provider/model[#variant]"
        )

    body = text.split("---", 2)[2] if text.startswith("---") else text
    if not re.search(r"\$ARGUMENTS|\$\d", body):
        warnings.append(
            f"{rel}: no $ARGUMENTS/$1 placeholder — args will be appended "
            "after a blank line"
        )


def main() -> int:
    if not COMMANDS.is_dir():
        print("FAIL: commands/ directory missing at repo root "
              "(bootstrap skips linking when absent)", file=sys.stderr)
        return 1

    errors: list[str] = []
    warnings: list[str] = []
    files = 0
    for path in sorted(COMMANDS.rglob("*")):
        if path.is_symlink():
            errors.append(f"{path.relative_to(ROOT)}: symlinks are forbidden "
                           "inside commands/ — plain files only")
            continue
        if path.is_dir():
            for segment in path.relative_to(COMMANDS).parts:
                if not SEGMENT_RE.match(segment):
                    errors.append(
                        f"{path.relative_to(ROOT)}: directory segment "
                        f"'{segment}' is not lowercase-hyphen"
                    )
            continue
        files += 1
        check_file(path, errors, warnings)

    for w in warnings:
        print(f"WARN: {w}")
    if errors:
        print(f"FAIL: {len(errors)} problem(s)")
        for e in errors:
            print(f"  - {e}")
        return 1
    print(f"OK: {files} command(s) validated under commands/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
