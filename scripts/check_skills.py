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
- taxonomy.csv Brief descriptions equal the SKILL.md frontmatter description.
  Run with `--sync` to regenerate stale briefs from the frontmatter.
- frontmatter descriptions are unique across all subject areas.

Exit code 0 means all checks pass.
"""

import csv
import io
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Orchestrator skills are intentionally short (they only sequence sub-skills)
# and their descriptions summarize orchestration instead of the full formula.
ORCHESTRATORS = {"python-new-project", "web-new-project", "fleet-orchestrator", "c-new-project", "arch-diagram-workflow", "cpp-new-project", "cpp-new-embedded-project", "cpp-new-linux-project"}

# Tokens that look like slugs but are not (library names, config keys).
IGNORE_TOKENS = {"python-docx", "c-skills", "c-ares", "arch-skills", "cpp-skills"}

MIN_LINES, MAX_LINES = 60, 120
MAX_DESCRIPTION_CHARS = 600
REQUIRED_HEADINGS = ("## Scope", "## Workflow", "## Rules", "## Done when")
ALLOWED_STATUSES = {"ready", "planned", "draft", "deprecated"}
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
            value = value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            fields[key.strip()] = value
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


def sync_briefs(area: Path) -> list[str]:
    """Rewrite stale taxonomy Brief descriptions from SKILL.md frontmatter.

    Only the physical lines whose Brief description changed are rewritten, so
    the rest of the file (including mixed line endings) stays byte-identical.
    Returns the slugs whose Brief description changed.
    """
    taxonomy = area / "taxonomy.csv"
    if not taxonomy.is_file():
        return []
    has_bom = taxonomy.read_bytes().startswith(b"\xef\xbb\xbf")
    encoding = "utf-8-sig" if has_bom else "utf-8"
    with taxonomy.open(newline="", encoding=encoding) as handle:
        lines = handle.readlines()
    if not lines:
        return []
    header = next(csv.reader([lines[0].rstrip("\r\n")]))
    slug_col = header.index("Slug")
    brief_col = header.index("Brief description")

    changed = []
    for i, line in enumerate(lines[1:], 1):
        body = line.rstrip("\r\n")
        fields = next(csv.reader([body]))
        if len(fields) != len(header):
            continue
        slug = fields[slug_col]
        skill = area / slug / "SKILL.md"
        if not skill.is_file():
            continue
        fm = parse_frontmatter(skill.read_text())
        if fm is None or "description" not in fm:
            continue
        if fields[brief_col] != fm["description"]:
            fields[brief_col] = fm["description"]
            buffer = io.StringIO()
            csv.writer(buffer, lineterminator="").writerow(fields)
            lines[i] = buffer.getvalue() + line[len(body):]
            changed.append(slug)

    if changed:
        with taxonomy.open("w", newline="", encoding=encoding) as handle:
            handle.writelines(lines)
    return changed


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
        if row["Status"].strip() not in ALLOWED_STATUSES:
            errors.append(
                f"{area.name}: taxonomy row '{row['Slug']}' has unknown status "
                f"'{row['Status']}'; expected one of {sorted(ALLOWED_STATUSES)}"
            )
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

        if len(desc) > MAX_DESCRIPTION_CHARS:
            errors.append(
                f"{relative_path}: description is {len(desc)} chars, "
                f"limit {MAX_DESCRIPTION_CHARS}"
            )
        for heading in REQUIRED_HEADINGS:
            if heading not in lines:
                errors.append(f"{relative_path}: missing required heading '{heading}'")
        if slug in rows_by_slug and rows_by_slug[slug]["Brief description"] != desc:
            errors.append(
                f"{relative_path}: taxonomy.csv Brief description is stale; "
                "run scripts/check_skills.py --sync"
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


def check_orchestrators_listed(
    areas: list[Path],
    errors: list[str],
    orchestrators: set[str] = ORCHESTRATORS,
) -> None:
    """Report orchestrators named in ORCHESTRATORS that no taxonomy.csv lists."""
    listed: set[str] = set()
    for area in areas:
        taxonomy = area / "taxonomy.csv"
        if taxonomy.is_file():
            with taxonomy.open(newline="", encoding="utf-8-sig") as handle:
                listed |= {row["Slug"] for row in csv.DictReader(handle)}
    for slug in sorted(orchestrators - listed):
        errors.append(f"orchestrator '{slug}' is not listed in any taxonomy.csv")


def check_readme_counts(
    areas: list[Path], errors: list[str], readme: Path = ROOT / "README.md"
) -> None:
    """Compare the skill count README states for each area with its taxonomy rows."""
    text = re.sub(r"\s+", " ", readme.read_text(encoding="utf-8"))
    for area in areas:
        taxonomy = area / "taxonomy.csv"
        if not taxonomy.is_file():
            continue
        with taxonomy.open(newline="", encoding="utf-8-sig") as handle:
            actual = sum(1 for _ in csv.DictReader(handle))
        match = re.search(
            rf"`{re.escape(area.name)}/`[^`]*?\((\d+)\s+skills", text
        )
        if match is None:
            errors.append(f"README does not state a skill count for {area.name}/")
        elif int(match.group(1)) != actual:
            errors.append(
                f"README says {match.group(1)} skills for {area.name}/ "
                f"but taxonomy.csv lists {actual}"
            )


def check_not_for_targets(areas: list[Path], errors: list[str]) -> None:
    """Every '(see <slug>)' in a Not for clause must name a slug in some taxonomy."""
    known: set[str] = set()
    for area in areas:
        taxonomy = area / "taxonomy.csv"
        if taxonomy.is_file():
            with taxonomy.open(newline="", encoding="utf-8-sig") as handle:
                known |= {row["Slug"] for row in csv.DictReader(handle)}
    for area in areas:
        for skill_md in sorted(area.glob("*/SKILL.md")):
            fm = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
            if not fm:
                continue
            _, separator, exclusions = fm.get("description", "").partition("Not for ")
            if not separator:
                continue
            for target in re.findall(r"\(see ([a-z0-9-]+)\)", exclusions):
                if target not in known:
                    errors.append(
                        f"{skill_md.parent.name}: Not for clause points to unknown slug '{target}'"
                    )


def check_unique_descriptions(areas: list[Path], errors: list[str], root: Path = ROOT) -> None:
    """Report skills whose frontmatter description duplicates another skill's."""
    owners: dict[str, list[str]] = {}
    for area in areas:
        for path in sorted(area.glob("*/SKILL.md")):
            fm = parse_frontmatter(path.read_text())
            if fm and fm.get("description"):
                owners.setdefault(fm["description"], []).append(str(path.relative_to(root)))
    for paths in owners.values():
        if len(paths) > 1:
            errors.append(f"duplicate description shared by {', '.join(paths)}")


def main() -> int:
    areas = sorted(
        d for d in ROOT.iterdir()
        if d.is_dir() and d.name.endswith("-skills")
    )
    if not areas:
        print("no <subject>-skills/ areas found", file=sys.stderr)
        return 1

    if "--sync" in sys.argv[1:]:
        for area in areas:
            for slug in sync_briefs(area):
                print(f"synced {area.name}/taxonomy.csv: Brief for {slug}")

    errors: list[str] = []
    for area in areas:
        check_area(area, errors)
    check_unique_descriptions(areas, errors)
    check_orchestrators_listed(areas, errors)
    check_readme_counts(areas, errors)
    check_not_for_targets(areas, errors)

    if errors:
        print(f"FAIL: {len(errors)} problem(s)")
        for e in errors:
            print(f"  - {e}")
        return 1
    print(f"OK: {len(areas)} subject area(s) validated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
