#!/usr/bin/env python3
"""Validate skill repositories: layout, frontmatter, cross-references, taxonomy.

A subject area is any top-level `<subject>-skills/` folder containing a
`taxonomy.csv`. For each area this checks:

- every `<slug>/SKILL.md` exists, its frontmatter `name` equals the directory
  name, and its slug carries the subject prefix;
- the frontmatter `description` follows the formula
  `Use when <trigger>. Covers <X, Y>. Not for <Z> (see <skill-slug>).`;
- length is 60-120 lines (orchestrators are exempt, see ORCHESTRATORS);
- every slug reference inside SKILL.md files and every `Depends-on` entry in
  the taxonomy resolves to a slug in the same subject area;
- the `Depends-on` graph is a DAG (a cycle means bidirectional routing
  references leaked into what should be true prerequisites);
- taxonomy rows and skill directories are in sync (rows with Status "planned"
  may not have a directory yet);
- Not-for descriptions do not use generic owner phrases, and any frontmatter
  `Depends-on` list resolves in the same area and matches its taxonomy row.

Exit code 0 means all checks pass.
"""

import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Orchestrator skills are intentionally short (they only sequence sub-skills)
# and their descriptions summarize orchestration instead of the full formula.
ORCHESTRATORS = {"python-new-project", "web-new-project", "fleet-orchestrator", "c-new-project", "arch-diagram-workflow"}

# Tokens that look like slugs but are not (library names, config keys).
IGNORE_TOKENS = {"python-docx", "c-skills", "c-ares", "arch-skills"}

MIN_LINES, MAX_LINES = 60, 120
GENERIC_OWNER_RE = re.compile(
    r"\b(?:the |a |an )?(?:matching|appropriate|relevant) "
    r"(?:(?:notation|tool|individual) )?skills?\b",
    re.IGNORECASE,
)


def parse_frontmatter(text: str) -> dict | None:
    m = re.match(r"\A---\n(.*?)\n---\n", text, re.DOTALL)
    if not m:
        return None
    fields = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            key, _, value = line.partition(":")
            fields[key.strip()] = value.strip()
    return fields


def depends_on_graph(rows: list[dict]) -> dict[str, list[str]]:
    """Return {slug: [dependency slugs]} for taxonomy rows."""
    graph = {}
    for row in rows:
        deps = row.get("Depends-on", "").strip()
        graph[row["Slug"]] = [
            d.strip() for d in deps.split(";") if d.strip()
        ]
    return graph


def find_cycles(graph: dict[str, list[str]]) -> list[list[str]]:
    """Return distinct cycles in a directed graph as node paths.

    Each cycle is reported once, rotated so it starts at its
    alphabetically smallest node.
    """
    WHITE, GRAY, BLACK = 0, 1, 2
    color = {node: WHITE for node in graph}
    stack: list[str] = []
    cycles: list[list[str]] = []
    seen: set[tuple[str, ...]] = set()

    def visit(node: str) -> None:
        color[node] = GRAY
        stack.append(node)
        for dep in graph.get(node, []):
            if dep not in color:
                continue  # unknown slugs are reported by other checks
            if color[dep] == GRAY:
                cycle = stack[stack.index(dep):]
                k = cycle.index(min(cycle))
                key = tuple(cycle[k:] + cycle[:k])
                if key not in seen:
                    seen.add(key)
                    cycles.append(list(key))
            elif color[dep] == WHITE:
                visit(dep)
        stack.pop()
        color[node] = BLACK

    for node in sorted(graph):
        if color[node] == WHITE:
            visit(node)
    return cycles


def parse_dependencies(value: str) -> list[str]:
    return [item.strip() for item in value.split(";") if item.strip()]


def check_routing_owner(label: str, description: str, errors: list[str]) -> None:
    _, separator, exclusions = description.partition("Not for ")
    if separator and GENERIC_OWNER_RE.search(exclusions):
        errors.append(
            f"{label}: generic owner phrase in Not for clause; "
            "name the exact owning slug or mark the concern out of scope"
        )


def check_area(area: Path, errors: list[str], root: Path = ROOT) -> None:
    subject = area.name[: -len("-skills")]
    prefix = subject + "-"
    taxonomy = area / "taxonomy.csv"
    if not taxonomy.is_file():
        errors.append(f"{area.name}: missing taxonomy.csv")
        return

    with taxonomy.open(newline="") as handle:
        rows = list(csv.DictReader(handle))
    csv_slugs = {r["Slug"] for r in rows}
    rows_by_slug = {row["Slug"]: row for row in rows}
    dirs = {d.name for d in area.iterdir() if d.is_dir() and (d / "SKILL.md").is_file()}

    for slug in sorted(dirs - csv_slugs):
        errors.append(f"{area.name}/{slug}: no row in taxonomy.csv")
    for row in rows:
        if row["Slug"] not in dirs and row["Status"].strip().lower() != "planned":
            errors.append(
                f"{area.name}: taxonomy row '{row['Slug']}' (status "
                f"'{row['Status']}') has no skill directory"
            )

    slug_re = re.compile(rf"{re.escape(prefix)}[a-z0-9]+(?:-[a-z0-9]+)*")
    for slug in sorted(dirs):
        path = area / slug / "SKILL.md"
        text = path.read_text()
        lines = text.splitlines()

        fm = parse_frontmatter(text)
        if fm is None:
            errors.append(f"{path.relative_to(root)}: missing frontmatter")
            continue
        if fm.get("name") != slug:
            errors.append(
                f"{path.relative_to(root)}: frontmatter name "
                f"'{fm.get('name')}' != directory name"
            )
        if not slug.startswith(prefix):
            errors.append(f"{path.relative_to(root)}: slug lacks '{prefix}' prefix")

        desc = fm.get("description", "")
        relative_path = path.relative_to(root)
        check_routing_owner(str(relative_path), desc, errors)
        fragments = ["Use when "]
        if slug not in ORCHESTRATORS:
            fragments += [". Covers ", ". Not for "]
        for fragment in fragments:
            if fragment not in f"{desc}.":
                errors.append(
                    f"{relative_path}: description missing '{fragment.strip()}' clause"
                )

        n = len(lines)
        if slug not in ORCHESTRATORS and not MIN_LINES <= n <= MAX_LINES:
            errors.append(f"{relative_path}: {n} lines, expected {MIN_LINES}-{MAX_LINES}")

        if "Depends-on" in fm:
            frontmatter_deps = parse_dependencies(fm["Depends-on"])
            for dep in frontmatter_deps:
                if dep not in csv_slugs:
                    errors.append(
                        f"{relative_path}: frontmatter Depends-on unknown slug '{dep}'"
                    )
            # A missing taxonomy row is reported above; only compare when it exists.
            if slug in rows_by_slug:
                taxonomy_deps = parse_dependencies(
                    rows_by_slug[slug].get("Depends-on", "")
                )
                if set(frontmatter_deps) != set(taxonomy_deps):
                    errors.append(
                        f"{relative_path}: frontmatter Depends-on does not match "
                        f"taxonomy.csv ({'; '.join(taxonomy_deps) or 'none'})"
                    )

        for lineno, line in enumerate(lines, 1):
            for m in slug_re.finditer(line):
                ref = m.group()
                if ref in IGNORE_TOKENS:
                    continue
                prev = line[m.start() - 1] if m.start() else ""
                if prev and (prev.isalnum() or prev in "._-"):
                    # Matched inside a larger token, not a slug reference:
                    # `.python-version`, `-ffunction-sections`, `--dynamic-list`.
                    continue
                if ref not in csv_slugs:
                    errors.append(
                        f"{relative_path}:{lineno}: unresolved reference '{ref}'"
                    )

    for row in rows:
        check_routing_owner(
            f"{area.name}/taxonomy.csv:{row['Slug']}",
            row.get("Brief description", ""),
            errors,
        )
        deps = row.get("Depends-on", "").strip()
        for dep in (d.strip() for d in deps.split(";")):
            if dep and dep not in csv_slugs:
                errors.append(
                    f"{area.name}/taxonomy.csv: '{row['Slug']}' depends on "
                    f"unknown slug '{dep}'"
                )

    graph = depends_on_graph(rows)
    for cycle in find_cycles(graph):
        path = " -> ".join(cycle + [cycle[0]])
        errors.append(
            f"{area.name}/taxonomy.csv: Depends-on cycle: {path}"
        )


def main() -> int:
    areas = sorted(
        d for d in ROOT.iterdir()
        if d.is_dir() and d.name.endswith("-skills")
    )
    if not areas:
        print("no <subject>-skills/ areas found", file=sys.stderr)
        return 1

    errors: list[str] = []
    for area in areas:
        check_area(area, errors)

    if errors:
        print(f"FAIL: {len(errors)} problem(s)")
        for e in errors:
            print(f"  - {e}")
        return 1
    print(f"OK: {len(areas)} subject area(s) validated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
