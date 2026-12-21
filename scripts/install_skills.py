#!/usr/bin/env python3
"""Install skill folders into a global or project skills root of a consumer tool.

Location layout is owned by the selected --target (default: opencode, see
scripts/targets/): the target resolves the install root from --global/--home
or --project/cwd, defines the lockfile location, and performs the copy.
Nothing OpenCode-specific belongs in this file.

Commands:

- `install <slug>... [--subject X | --group "<Classification>" | --all]
  [--with-deps] [--global] [--force] [--dry-run]` - copy skill directories
  (verbatim, directory form) into the install root. Selection is by slug(s),
  one whole subject area, one taxonomy Classification group, or everything.
  Pre-flight runs check_skills.py and refuses on failure. Rows whose Status is
  `planned` (reserved slug, no directory yet) are skipped and counted.
  `--with-deps` adds
  the transitive closure over taxonomy `Depends-on` (true prerequisites only;
  `see <slug>` routing references are not dependencies).
  description refs. Targets not recorded in the lockfile are foreign: abort
  with a conflict list unless `--force` overwrites and adopts them.
- `list [--subject X]` - catalog view from taxonomy.csv with per-skill
  install status against the resolved install root.
- `status` - per lockfile entry: missing / drifted / outdated / up-to-date.
- `update [--force] [--dry-run]` - re-copy outdated skills; drifted skills
  abort the update unless `--force` re-copies them too.
- `uninstall <slug>... | --all` - remove installer-managed skills only;
  foreign files are never touched.
- `catalog [--out dist/catalog] [--subject X]` - emit an OpenCode V2 HTTP
  catalog (index.json + <name>/<file> trees) for hosting; version numbers
  are content hashes so consumer caches refresh on change. Generation
  only - hosting the directory is the user's responsibility; prints
  copy-paste serve + skills-config commands after each run.
- `enable [--project DIR] / disable [--project DIR]` - zero-copy mode:
  merge (or remove) this checkout's `<subject>-skills/` paths into the
  project's skills config array, preserving comments and formatting of
  everything else. Idempotent; foreign entries are never touched.
- `gate [--project DIR] [--effect ask|deny]` - draft-gating: add skill
  permission rules ({action: skill, resource: <slug>, effect: ask|deny})
  for installed skills whose taxonomy Status is draft, using the same
  JSONC-preserving merge. Idempotent; foreign rules untouched.
- `install --agent` - additionally generate one `<subject>-mentor.md`
  agent file per installed subject area (mode primary, skill permissions
  scoped to the installed slugs). Drift-protected via the lockfile
  agents section; user-edited or foreign files are skipped without
  --force.
- `--resolve-paths` (top-level) - print resolved paths and exit 0.

Installer-managed means recorded in the lockfile as
`slug -> {source, files: {relpath: sha256}, installed_at}`. Adopted-foreign
entries keep source "adopted": uninstallable, never updated.
"""

import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from targets import get_target, target_names  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def resolve_install_root(args, target) -> Path:
    scope = "global" if args.use_global else "project"
    return target.resolve_location(scope, args.home, args.project,
                                   os.getcwd(), os.environ)


def add_location_args(parser: argparse.ArgumentParser, top: bool) -> None:
    """Location/target flags, accepted at top level and inside subcommands.

    Subparser copies use SUPPRESS so an omitted flag keeps the top-level
    value instead of clobbering it with None.
    """
    d = None if top else argparse.SUPPRESS
    parser.add_argument("--home", metavar="DIR", default=d,
                        help="fake home root for global installs")
    parser.add_argument("--project", metavar="DIR", default=d,
                        help="consumer project root (default: cwd; conflicts with --global)")
    parser.add_argument("--global", dest="use_global", action="store_true",
                        default=d, help="use global skills root (conflicts with --project)")
    parser.add_argument("--target", metavar="NAME", default=d,
                        choices=target_names(),
                        help="install target (default: opencode)")


def load_catalog() -> dict[str, dict[str, dict]]:
    """Return {subject: {slug: taxonomy row}} for every <subject>-skills area."""
    catalog = {}
    for area in sorted(
        d for d in ROOT.iterdir()
        if d.is_dir() and d.name.endswith("-skills") and (d / "taxonomy.csv").is_file()
    ):
        subject = area.name[: -len("-skills")]
        with (area / "taxonomy.csv").open(encoding="utf-8-sig") as f:
            catalog[subject] = {r["Slug"].strip(): r for r in csv.DictReader(f)}
    return catalog


def flatten(catalog) -> dict[str, tuple[str, dict]]:
    """Return {slug: (subject, row)} across all subject areas."""
    return {slug: (subject, row)
            for subject, rows in catalog.items() for slug, row in rows.items()}


def dependency_closure(seeds: list[str], flat) -> tuple[list[str], dict[str, str]]:
    """BFS closure over Depends-on (true prerequisites only).

    `see <slug>` routing references in descriptions are deliberately NOT
    followed: they are bidirectional "not for that topic" pointers and
    would pull whole skill clusters into the closure.

    Returns (plan, added) where added maps each added slug to a report
    string with its reason and parent chain, e.g.
    `dep of python-new-project <- python-debugging`.
    """
    plan = list(seeds)
    parent: dict[str, str] = {}
    reason: dict[str, str] = {}
    queue = list(seeds)
    while queue:
        slug = queue.pop(0)
        subject, row = flat[slug]
        area_slugs = {s for s, (sub, _) in flat.items() if sub == subject}
        deps = [d.strip() for d in row.get("Depends-on", "").split(";") if d.strip()]
        for dep in deps:
            if dep in area_slugs and dep not in plan:
                reason[dep] = "dep of"
                parent[dep] = slug
                plan.append(dep)
                queue.append(dep)
    added = {}
    for dep in reason:
        chain, cur = [], dep
        while cur in parent:
            cur = parent[cur]
            chain.append(cur)
        added[dep] = f"{reason[dep]} " + " <- ".join(chain)
    return plan, added


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def hash_tree(directory: Path) -> dict[str, str]:
    """sha256 of every file under a directory, keyed by relative posix path."""
    return {p.relative_to(directory).as_posix(): sha256_file(p)
            for p in sorted(directory.rglob("*")) if p.is_file()}


def load_lockfile(path: Path) -> dict:
    if path.is_file():
        return json.loads(path.read_text())
    return {}


def save_lockfile(path: Path, lock: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(lock, indent=2, sort_keys=True) + "\n")


def classify(lock: dict, install_root: Path) -> dict[str, tuple[str, str]]:
    """slug -> (status, detail); precedence missing > drifted > outdated."""
    report = {}
    for slug, entry in sorted(lock.items()):
        if "files" not in entry:  # non-slug section (e.g. "agents")
            continue
        dst = install_root / slug
        if not dst.is_dir():
            report[slug] = ("missing", "installed directory is gone")
            continue
        installed = hash_tree(dst)
        drifted = sorted(f for f in installed.keys() | entry["files"].keys()
                         if installed.get(f) != entry["files"].get(f))
        if drifted:
            report[slug] = ("drifted", ", ".join(drifted))
            continue
        if entry.get("source", "adopted") != "adopted":
            src = ROOT / entry["source"]
            source = hash_tree(src) if src.is_dir() else {}
            stale = sorted(f for f in source.keys() | entry["files"].keys()
                           if source.get(f) != entry["files"].get(f))
            if stale:
                report[slug] = ("outdated", ", ".join(stale))
                continue
        report[slug] = ("up-to-date", "")
    return report


def select_slugs(args, flat, catalog) -> list[str] | None:
    """Resolve install selection to seed slugs, or None after printing an error."""
    if args.all_skills:
        return sorted(flat)
    if args.subject:
        if args.subject not in catalog:
            print(f"unknown subject '{args.subject}': no "
                  f"{args.subject}-skills/taxonomy.csv", file=sys.stderr)
            return None
        return sorted(catalog[args.subject])
    if args.group:
        want = args.group.strip().casefold()
        seeds = sorted(slug for slug, (_, row) in flat.items()
                       if row.get("Classification", "").strip().casefold() == want)
        if not seeds:
            groups = sorted({row.get("Classification", "").strip()
                             for _, row in flat.values()
                             if row.get("Classification", "").strip()})
            print(f"unknown group '{args.group}'; available groups: "
                  + ", ".join(groups), file=sys.stderr)
            return None
        return seeds
    if args.slugs:
        unknown = [s for s in args.slugs if s not in flat]
        if unknown:
            print(f"unknown slug(s): {', '.join(unknown)}", file=sys.stderr)
            return None
        return list(args.slugs)
    print("nothing selected: give slug(s), --subject X, --group X, or --all",
          file=sys.stderr)
    return None


def cmd_list(args, catalog, target) -> int:
    subjects = [args.subject] if args.subject else sorted(catalog)
    for subject in subjects:
        if subject not in catalog:
            print(f"unknown subject '{subject}': no {subject}-skills/taxonomy.csv",
                  file=sys.stderr)
            return 1
    install_root = resolve_install_root(args, target)
    lock = load_lockfile(target.lockfile_path(install_root))
    report = classify(lock, install_root)
    for subject in subjects:
        for slug, row in sorted(catalog[subject].items()):
            status = report.get(slug, ("not installed", ""))[0]
            print(f"{slug}\t{status}\t{row['Status'].strip()}"
                  f"\t{row['Skill'].strip()}")
    return 0


MENTOR_BODY = """You are the {title} mentor. When the user asks about {subject} \
topics, find the matching installed skill and load it before answering, and say
which skill you used. If no skill matches, answer from general knowledge and
name the closest skill area. Suggest installing missing skills with the
skills installer when a topic has no matching skill.
"""


def mentor_agent_text(subject: str, slugs: list[str]) -> str:
    """Deterministic agent markdown with skill rules scoped to slugs."""
    lines = [
        "---",
        f'description: "{subject.title()} mentor: routes questions to the '
        f'installed {subject}-* skills"',
        "mode: primary",
        "permissions:",
        "  - action: skill",
        '    resource: "*"',
        "    effect: deny",
    ]
    for slug in sorted(slugs):
        lines += ["  - action: skill", f"    resource: {slug}",
                  "    effect: allow"]
    lines += ["---", "", MENTOR_BODY.format(subject=subject,
                                            title=subject.title())]
    return "\n".join(lines)


def generate_agents(agents_dir: Path, lock: dict, flat, force: bool,
                    dry_run: bool) -> int:
    """Write one mentor agent file per installed subject; drift-protected.

    Lockfile "agents" section maps filename -> {sha256, generated_at}; an
    on-disk file whose hash differs from the stored one was user-edited and
    is skipped without --force (same for files with no stored hash).
    """
    subjects = sorted({flat[s][0] for s in lock if s in flat})
    if not subjects:
        print("no installer-managed skills; no agent files generated")
        return 0
    agents = lock.setdefault("agents", {})
    rc = 0
    for subject in subjects:
        slugs = sorted(s for s in lock if s in flat and flat[s][0] == subject)
        fname = f"{subject}-mentor.md"
        path = agents_dir / fname
        content = mentor_agent_text(subject, slugs)
        stored = agents.get(fname, {}).get("sha256")
        if path.is_file():
            on_disk = hashlib.sha256(path.read_bytes()).hexdigest()
            if stored is None and not force:
                print(f"FAIL: {path} exists but is not installer-generated; "
                      "refusing to overwrite (use --force)", file=sys.stderr)
                rc = 1
                continue
            if stored is not None and on_disk != stored and not force:
                print(f"warning: {path} was edited locally; skipping "
                      "(use --force to overwrite)", file=sys.stderr)
                rc = 1
                continue
        if dry_run:
            print(f"[dry-run] would write agent: {path}")
            continue
        agents_dir.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
        agents[fname] = {"sha256": hashlib.sha256(
            content.encode()).hexdigest(), "generated_at": now_utc()}
        print(f"agent: {path} ({len(slugs)} skill(s) scoped)")
    return rc


def cmd_install(args, flat, catalog, target) -> int:
    seeds = select_slugs(args, flat, catalog)
    if seeds is None:
        return 1

    pre = subprocess.run([sys.executable, str(ROOT / "scripts" / "check_skills.py")],
                         capture_output=True, text=True)
    if pre.returncode != 0:
        print("FAIL: pre-flight check_skills.py failed; refusing to install",
              file=sys.stderr)
        print((pre.stdout + pre.stderr).strip())
        return 1

    plan, added = (dependency_closure(seeds, flat) if args.with_deps
                   else (list(seeds), {}))

    install_root = resolve_install_root(args, target)
    lockfile_path = target.lockfile_path(install_root)
    lock = load_lockfile(lockfile_path)

    if target.conflicts_only_selected:
        selected = [s for s in plan if flat[s][1]["Status"].strip().lower() != "planned"]
        unsafe = [s for s in selected if (install_root / s).is_symlink()
                  or ((install_root / s).exists() and not (install_root / s).is_dir())]
        if unsafe:
            print("FAIL: selected destinations are symlinks or non-directories: "
                  + ", ".join(unsafe), file=sys.stderr)
            return 1
        nested_links = [s for s in selected if (install_root / s).is_dir()
                        and any(p.is_symlink() for p in (install_root / s).rglob("*"))]
        if nested_links and not args.force:
            print("FAIL: selected skill directories contain symlinks: "
                  + ", ".join(nested_links) + " (use --force to replace them)",
                  file=sys.stderr)
            return 1
        existing = {s for s in selected if (install_root / s).exists()}
        drifted = [s for s, (state, _) in classify(lock, install_root).items()
                   if s in selected and state == "drifted"]
        if drifted and not args.force:
            print("FAIL: locally modified skills would be overwritten: "
                  + ", ".join(drifted) + " (use --force)", file=sys.stderr)
            return 1
    else:
        existing = {d.name for d in install_root.iterdir() if d.is_dir()
                    and (d / "SKILL.md").is_file()} if install_root.is_dir() else set()
    conflicts = sorted(existing - set(lock))
    if conflicts and not args.force:
        print(f"FAIL: {len(conflicts)} conflict(s): target exists but is not "
              "installer-managed", file=sys.stderr)
        for c in conflicts:
            print(f"  - {install_root / c}")
        print("re-run with --force to overwrite and adopt", file=sys.stderr)
        return 1

    tag = "[dry-run] " if args.dry_run else ""
    for slug, why in added.items():
        print(f"+ {slug} ({why})")

    drafts = 0
    planned_skipped = 0
    for slug in plan:
        subject, row = flat[slug]
        status = row["Status"].strip().lower()
        if status == "planned":
            planned_skipped += 1
            continue  # taxonomy row reserved for a future skill, no directory
        src = ROOT / f"{subject}-skills" / slug
        dst = install_root / slug
        if status == "draft":
            drafts += 1
        verb = "would copy" if args.dry_run else ("adopt+copy" if slug in conflicts else "copy")
        print(f"{tag}{verb}: {src.relative_to(ROOT)}/ -> {dst}")
        target.permission_hook("install", slug, {"source": str(src), "dest": str(dst)})
        if not args.dry_run:
            if target.conflicts_only_selected and args.force and dst.exists():
                shutil.rmtree(dst)
            target.copy_skill(src, dst)
            lock[slug] = {"source": f"{subject}-skills/{slug}",
                          "files": hash_tree(dst), "installed_at": now_utc()}

    if args.force and not args.dry_run:
        for c in conflicts:
            if c not in plan:  # foreign dir adopted as-is
                lock[c] = {"source": "adopted",
                           "files": hash_tree(install_root / c),
                           "installed_at": now_utc()}
                print(f"adopt: {install_root / c} (foreign, recorded in lockfile)")

    agent_rc = 0
    if args.agent:
        agent_rc = generate_agents(target.agents_dir(install_root), lock,
                                   flat, args.force, args.dry_run)

    if not args.dry_run:
        save_lockfile(lockfile_path, lock)
        print(f"lockfile: {lockfile_path}")

    if planned_skipped:
        print(f"skipped {planned_skipped} planned skill(s): taxonomy row "
              "reserved, no skill directory yet")
    if drafts:
        print(f"warning: installed {drafts} draft skill(s)")
    return agent_rc


def cmd_status(args, target) -> int:
    install_root = resolve_install_root(args, target)
    lock = load_lockfile(target.lockfile_path(install_root))
    if not lock:
        print("no installer-managed skills")
        return 0
    report = classify(lock, install_root)
    for slug, (status, detail) in report.items():
        print(f"{status} {slug}" + (f" ({detail})" if detail else ""))
    return 0 if all(s == "up-to-date" for s, _ in report.values()) else 1


def cmd_update(args, target) -> int:
    install_root = resolve_install_root(args, target)
    lockfile_path = target.lockfile_path(install_root)
    lock = load_lockfile(lockfile_path)
    if not lock:
        print("no installer-managed skills")
        return 0
    if target.conflicts_only_selected:
        symlinks = sorted(s for s, entry in lock.items()
                          if "files" in entry and (install_root / s).is_symlink())
        if symlinks:
            print("FAIL: managed skill destinations are symlinks: "
                  + ", ".join(symlinks), file=sys.stderr)
            return 1
    report = classify(lock, install_root)
    drifted = [s for s, (st, _) in report.items() if st == "drifted"]
    outdated = [s for s, (st, _) in report.items() if st == "outdated"]
    missing = [s for s, (st, _) in report.items() if st == "missing"]

    if drifted and not args.force:
        print(f"FAIL: {len(drifted)} drifted skill(s): local edits would be "
              "lost", file=sys.stderr)
        for s in drifted:
            print(f"  - {install_root / s}: {report[s][1]}")
        print("re-run with --force to overwrite local edits", file=sys.stderr)
        return 1

    tag = "[dry-run] " if args.dry_run else ""
    targets_ = outdated + missing
    if args.force:
        targets_ += [s for s in drifted if lock[s].get("source", "adopted") != "adopted"]
    for s in drifted:
        if lock[s].get("source", "adopted") == "adopted":
            print(f"note: {s} is adopted-foreign and drifted; cannot re-copy "
                  "from source", file=sys.stderr)

    if not targets_:
        print("all installer-managed skills up to date")
        return 0
    for slug in targets_:
        src = ROOT / lock[slug]["source"]
        dst = install_root / slug
        print(f"{tag}update ({report[slug][0]}): {src.relative_to(ROOT)}/ -> {dst}")
        target.permission_hook("update", slug, {"source": str(src), "dest": str(dst)})
        if not args.dry_run:
            shutil.rmtree(dst, ignore_errors=True)
            target.copy_skill(src, dst)
            lock[slug] = {"source": lock[slug]["source"],
                          "files": hash_tree(dst), "installed_at": now_utc()}
    if not args.dry_run:
        save_lockfile(lockfile_path, lock)
        print(f"lockfile: {lockfile_path}")
    return 0


def catalog_skill_files(src: Path) -> dict[str, str]:
    """relpath -> sha256 for every publishable file in a skill directory."""
    files = {}
    for p in sorted(src.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(src)
        if any(part.startswith(".") or part == "__pycache__" for part in rel.parts):
            continue
        files[rel.as_posix()] = sha256_file(p)
    return files


def _skip_ignorable(text: str, i: int) -> int:
    """Index of the next non-whitespace, non-comment char at or after i."""
    n = len(text)
    while i < n:
        if text[i].isspace():
            i += 1
        elif text.startswith("//", i):
            j = text.find("\n", i)
            i = n if j < 0 else j + 1
        elif text.startswith("/*", i):
            j = text.find("*/", i)
            i = n if j < 0 else j + 2
        else:
            break
    return i


def _match_close(text: str, i: int) -> int:
    """Index just past the bracket opened at i, skipping strings/comments."""
    depth = 0
    in_str = esc = False
    n = len(text)
    while i < n:
        c = text[i]
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
        elif c == '"':
            in_str = True
        elif text.startswith("//", i):
            j = text.find("\n", i)
            i = n if j < 0 else j + 1
            continue
        elif text.startswith("/*", i):
            j = text.find("*/", i)
            i = n if j < 0 else j + 2
            continue
        elif c in "[{":
            depth += 1
        elif c in "]}":
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    raise ValueError("unbalanced brackets in config")


def _member_spans(text: str, open_i: int, close_end: int) -> list[tuple[int, int]]:
    """Trimmed (start, end) spans of top-level members of an array or object."""
    spans: list[tuple[int, int]] = []
    start = None
    depth = 0
    in_str = esc = False
    i = open_i + 1
    n = close_end - 1
    while i < n:
        c = text[i]
        if start is None and not in_str:
            if c.isspace() or text.startswith("//", i) or text.startswith("/*", i):
                i = _skip_ignorable(text, i)
                continue
            start = i
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
        elif c == '"':
            in_str = True
        elif c in "[{":
            depth += 1
        elif c in "]}":
            depth -= 1
        elif c == "," and depth == 0:
            end = start
            while i > end and text[i - 1].isspace():
                i -= 1
            if i > start:
                spans.append((start, i))
            start = None
        i += 1
    if start is not None:
        end = n
        while end > start and text[end - 1].isspace():
            end -= 1
        if end > start:
            spans.append((start, end))
    return spans


def _find_key_value(text: str, key: str) -> int | None:
    """Value start index for a top-level object key, or None."""
    depth = 0
    in_str = esc = False
    n = len(text)
    needle = f'"{key}"'
    i = 0
    while i < n:
        c = text[i]
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
            i += 1
            continue
        if text.startswith("//", i):
            j = text.find("\n", i)
            i = n if j < 0 else j + 1
            continue
        if text.startswith("/*", i):
            j = text.find("*/", i)
            i = n if j < 0 else j + 2
            continue
        if c == '"':
            if depth == 1 and text.startswith(needle, i):
                j = _skip_ignorable(text, i + len(needle))
                if j < n and text[j] == ":":
                    return _skip_ignorable(text, j + 1)
            in_str = True
            i += 1
            continue
        if c in "[{":
            depth += 1
        elif c in "]}":
            depth -= 1
        i += 1
    return None


def _indent_of(text: str, pos: int) -> str:
    line_start = text.rfind("\n", 0, pos) + 1
    prefix = text[line_start:pos]
    return prefix if prefix.strip() == "" else ""


def _insert_after_last(text: str, open_i: int, close_end: int,
                       entry: str) -> str:
    """Insert `, entry` after the last member of the container, or as first."""
    members = _member_spans(text, open_i, close_end)
    if not members:
        return text[:open_i + 1] + " " + entry + " " + text[close_end - 1:]
    last_start, last_end = members[-1]
    after = _skip_ignorable(text, last_end)
    if after < close_end - 1 and text[after] == ",":
        # trailing comma: append after it so the comma stays inside the list
        sep = "\n" + _indent_of(text, last_start) if "\n" in text[open_i + 1:close_end - 1] else " "
        return text[:after + 1] + sep + entry + text[after + 1:]
    if "\n" in text[open_i + 1:close_end - 1]:
        ins = ",\n" + _indent_of(text, last_start) + entry
    else:
        ins = ", " + entry
    return text[:last_end] + ins + text[last_end:]


def strip_jsonc_comments(text: str) -> str:
    """Remove // and /* */ comments that are outside strings."""
    out = []
    in_str = esc = False
    i = 0
    n = len(text)
    while i < n:
        c = text[i]
        if in_str:
            out.append(c)
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
            i += 1
            continue
        if c == '"':
            in_str = True
            out.append(c)
            i += 1
            continue
        if text.startswith("//", i):
            j = text.find("\n", i)
            i = n if j < 0 else j + 1
            continue
        if text.startswith("/*", i):
            j = text.find("*/", i)
            i = n if j < 0 else j + 2
            continue
        out.append(c)
        i += 1
    return "".join(out)


def _strip_trailing_commas(text: str) -> str:
    """Remove commas immediately before }/] (JSONC allows them, json doesn't)."""
    return re.sub(r",(\s*[}\]])", r"\1", text)


def write_valid_jsonc(path: Path, new_text: str, original: str | None) -> bool:
    """Write only if the result parses as JSONC; restore original on failure."""
    try:
        parsed = json.loads(strip_jsonc_comments(new_text))
        if not isinstance(parsed, dict):
            raise ValueError("config root is not an object")
    except (ValueError, json.JSONDecodeError):
        try:
            parsed = json.loads(_strip_trailing_commas(
                strip_jsonc_comments(new_text)))
            if not isinstance(parsed, dict):
                raise ValueError("config root is not an object")
        except (ValueError, json.JSONDecodeError) as ex:
            print(f"FAIL: edit of {path} produced invalid JSON ({ex}); "
                  "leaving file unchanged", file=sys.stderr)
            if original is not None:
                path.write_text(original)
            return False
    path.write_text(new_text)
    return True


def jsonc_array_add(text: str, key: str, values: list[str]):
    """Add string values to a top-level array member; (text, added)."""
    want = {json.dumps(v) for v in values}
    v = _find_key_value(text, key)
    if v is not None and v < len(text) and text[v] == "[":
        close_end = _match_close(text, v)
        present = {text[s:e] for s, e in _member_spans(text, v, close_end)}
        missing = [val for val in values if json.dumps(val) not in present]
        if not missing:
            return text, []
        for val in missing:
            text = _insert_after_last(text, v, _match_close(text, v),
                                      json.dumps(val))
            v = _find_key_value(text, key)
        return text, missing
    if v is not None:
        raise ValueError(f'"{key}" exists but is not an array')
    entry = f'"{key}": [' + ", ".join(json.dumps(val) for val in values) + "]"
    return _insert_top_member(text, entry), list(values)


def _remove_spans(text: str, targets: list[tuple[int, int]]) -> str:
    """Delete member spans plus their separating comma/line, right-to-left."""
    for s, e in reversed(targets):
        after = _skip_ignorable(text, e)
        if after < len(text) and text[after] == ",":
            start, end = s, after + 1
        else:
            j = s - 1
            while j >= 0 and text[j].isspace():
                j -= 1
            if j >= 0 and text[j] == ",":
                start, end = j, e
            else:
                start, end = s, e
        line_start = text.rfind("\n", 0, start) + 1
        if text[line_start:start].strip() == "" and text[end:end + 1] == "\n":
            start, end = line_start, end + 1
        text = text[:start] + text[end:]
    return text


def jsonc_array_remove(text: str, key: str, values: list[str]):
    """Remove string values from a top-level array member; (text, removed)."""
    want = {json.dumps(v) for v in values}
    v = _find_key_value(text, key)
    if v is None or v >= len(text) or text[v] != "[":
        return text, []
    close_end = _match_close(text, v)
    targets = [(s, e) for s, e in _member_spans(text, v, close_end)
               if text[s:e] in want]
    removed = [json.loads(text[s:e]) for s, e in targets]
    return _remove_spans(text, targets), removed


def add_config_arg(parser: argparse.ArgumentParser, top: bool) -> None:
    """Explicit config-file flag for enable/disable (see explicit_config)."""
    parser.add_argument(
        "--config", metavar="FILE", default=None if top else argparse.SUPPRESS,
        help="edit this config file directly (created if missing), bypassing "
             "project/global config discovery; for container global configs")


def explicit_config(args) -> Path | None:
    """Resolved --config FILE path, or None when the flag was not given."""
    path = getattr(args, "config", None)
    return Path(path).expanduser().resolve() if path else None


def cmd_enable(args, target, catalog) -> int:
    entries = sorted(str((ROOT / f"{subject}-skills").resolve())
                     for subject in catalog)
    gate = non_ready_slugs(flatten(catalog))
    config = explicit_config(args)
    if config is not None:
        config.parent.mkdir(parents=True, exist_ok=True)
    else:
        project_base = target.project_base(args.project, os.getcwd())
        if not project_base.is_dir():
            print(f"FAIL: project directory does not exist: {project_base}",
                  file=sys.stderr)
            return 1
        config = target.find_config(project_base)
        if config is None:
            config = target.new_config_path(project_base)
    if not config.is_file():
        body_obj = {"skills": entries}
        if gate:
            body_obj["policies"] = [json.loads(_policy_obj_text(sl))
                                    for sl in gate]
        body = json.dumps(body_obj, indent=2) + "\n"
        if not write_valid_jsonc(config, body, None):
            return 1
        print(f"created: {config}")
        for entry in entries:
            print(f"enabled: {entry}")
        for sl in gate:
            print(f"gated (taxonomy not ready): {sl}")
        return 0
    original = config.read_text()
    try:
        new_text, added = jsonc_array_add(original, "skills", entries)
        new_text, gated = jsonc_policy_gate(new_text, gate)
    except ValueError as ex:
        print(f"FAIL: {config}: {ex}", file=sys.stderr)
        return 1
    if not added and not gated:
        print(f"already enabled: all subject paths present in {config}")
        return 0
    if not write_valid_jsonc(config, new_text, original):
        return 1
    for entry in added:
        print(f"enabled: {entry}")
    for sl in gated:
        print(f"gated (taxonomy not ready): {sl}")
    print(f"updated: {config}")
    return 0


def cmd_disable(args, target) -> int:
    catalog = load_catalog()
    entries = sorted(str((ROOT / f"{subject}-skills").resolve())
                     for subject in catalog)
    catalog_slugs = list(flatten(catalog))
    config = explicit_config(args)
    if config is None:
        project_base = target.project_base(args.project, os.getcwd())
        config = target.find_config(project_base)
        if config is None:
            print(f"no config file under {project_base}; nothing to disable")
            return 0
    if not config.is_file():
        print(f"no config file at {config}; nothing to disable")
        return 0
    original = config.read_text()
    new_text, removed = jsonc_array_remove(original, "skills", entries)
    new_text, ungated = jsonc_policy_ungate(new_text, catalog_slugs)
    if not removed and not ungated:
        print(f"no installer entries in {config}; nothing to disable")
        return 0
    if not write_valid_jsonc(config, new_text, original):
        return 1
    for entry in removed:
        print(f"disabled: {entry}")
    for sl in ungated:
        print(f"ungated: {sl}")
    print(f"updated: {config}")
    return 0


def _insert_top_member(text: str, member_text: str) -> str:
    """Insert a top-level object member after the opening brace."""
    brace = _skip_ignorable(text, 0)
    if brace >= len(text) or text[brace] != "{":
        raise ValueError("config root is not an object")
    close_end = _match_close(text, brace)
    members = _member_spans(text, brace, close_end)
    if members:
        last_start, last_end = members[-1]
        multiline = "\n" in text
        after = _skip_ignorable(text, last_end)
        if after < close_end - 1 and text[after] == ",":
            # trailing comma: append after it so the comma stays inside
            sep = "\n" + _indent_of(text, last_start) if multiline else " "
            return text[:after + 1] + sep + member_text + text[after + 1:]
        sep = ",\n" + _indent_of(text, last_start) if multiline else ", "
        return text[:last_end] + sep + member_text + text[last_end:]
    return text[:brace + 1] + "\n  " + member_text + "\n" + text[brace + 1:]


def _policy_obj_text(slug: str) -> str:
    return json.dumps({"action": "skill.use", "resource": slug,
                       "effect": "deny"})


def _policy_deny_members(text: str, v: int, close_end: int) -> dict:
    """Map resource -> (start, end) for installer skill.use deny statements."""
    ours = {}
    for s, e in _member_spans(text, v, close_end):
        try:
            rule = json.loads(strip_jsonc_comments(text[s:e]))
        except (ValueError, json.JSONDecodeError):
            continue
        if (isinstance(rule, dict) and rule.get("action") == "skill.use"
                and rule.get("effect") == "deny"
                and isinstance(rule.get("resource"), str)):
            ours[rule["resource"]] = (s, e)
    return ours


def jsonc_policy_gate(text: str, slugs: list[str]):
    """Add missing skill.use deny statements; (text, added).

    Policies are binary hard-denies (last match wins); foreign statements
    are never touched.
    """
    v = _find_key_value(text, "policies")
    if v is not None and v < len(text) and text[v] == "[":
        close_end = _match_close(text, v)
        ours = _policy_deny_members(text, v, close_end)
        missing = [sl for sl in slugs if sl not in ours]
        for sl in missing:
            v = _find_key_value(text, "policies")
            text = _insert_after_last(text, v, _match_close(text, v),
                                      _policy_obj_text(sl))
        return text, missing
    if v is not None:
        raise ValueError('"policies" exists but is not an array')
    member = ('"policies": ['
              + ", ".join(_policy_obj_text(sl) for sl in slugs) + "]")
    return _insert_top_member(text, member), list(slugs)


def jsonc_policy_ungate(text: str, slugs: list[str]):
    """Remove installer skill.use deny statements for slugs; (text, removed)."""
    gated = set(slugs)
    v = _find_key_value(text, "policies")
    if v is None or v >= len(text) or text[v] != "[":
        return text, []
    targets = [(s, e) for res, (s, e) in
               _policy_deny_members(text, v, _match_close(text, v)).items()
               if res in gated]
    removed = [json.loads(strip_jsonc_comments(text[s:e]))["resource"]
               for s, e in targets]
    return _remove_spans(text, targets), removed


def non_ready_slugs(flat) -> list[str]:
    """Catalog slugs whose taxonomy Status is not ready (draft/planned)."""
    return sorted(slug for slug, (_, row) in flat.items()
                  if row.get("Status", "").strip().lower() != "ready")


def cmd_gate(args, target) -> int:
    """Reconcile skill.use deny policies with taxonomy Status.

    Non-ready (draft/planned) slugs get a hard deny statement; denies for
    slugs that became ready are pruned. enable/disable already do this for
    their own writes; gate re-syncs a config after taxonomy changes.
    """
    config = explicit_config(args)
    if config is not None:
        config.parent.mkdir(parents=True, exist_ok=True)
    else:
        project_base = target.project_base(args.project, os.getcwd())
        if not project_base.is_dir():
            print(f"FAIL: project directory does not exist: {project_base}",
                  file=sys.stderr)
            return 1
        config = target.find_config(project_base)
        if config is None:
            config = target.new_config_path(project_base)
    flat = flatten(load_catalog())
    deny = non_ready_slugs(flat)
    non_ready = set(deny)
    ready = sorted(slug for slug in flat if slug not in non_ready)
    if not config.is_file():
        if not deny:
            print("no non-ready taxonomy skills; nothing to gate")
            return 0
        body = json.dumps({"policies": [json.loads(_policy_obj_text(sl))
                                        for sl in deny]}, indent=2) + "\n"
        if not write_valid_jsonc(config, body, None):
            return 1
        print(f"created: {config}")
        print(f"gated {len(deny)} non-ready skill(s) with skill.use deny")
        return 0
    original = config.read_text()
    try:
        new_text, added = jsonc_policy_gate(original, deny)
        new_text, removed = jsonc_policy_ungate(new_text, ready)
    except ValueError as ex:
        print(f"FAIL: {config}: {ex}", file=sys.stderr)
        return 1
    if not added and not removed:
        print(f"already in sync: {len(deny)} non-ready skill(s) gated")
        return 0
    if not write_valid_jsonc(config, new_text, original):
        return 1
    if added:
        print(f"gated {len(added)} non-ready skill(s) with skill.use deny")
    if removed:
        print(f"ungated {len(removed)} ready skill(s)")
    print(f"updated: {config}")
    return 0


def cmd_catalog(args, catalog) -> int:
    out = (ROOT / args.out).resolve()
    if ROOT not in out.parents:
        print(f"REFUSING to write catalog outside the repo: {out}", file=sys.stderr)
        return 1
    subjects = [args.subject] if args.subject else sorted(catalog)
    for subject in subjects:
        if subject not in catalog:
            print(f"unknown subject '{subject}': no {subject}-skills/taxonomy.csv",
                  file=sys.stderr)
            return 1

    planned = []  # (slug, src_dir, files, version)
    for subject in subjects:
        area = ROOT / f"{subject}-skills"
        for slug in sorted(catalog[subject]):
            src = area / slug
            if not src.is_dir():
                continue  # taxonomy row still planned, no skill directory yet
            files = catalog_skill_files(src)
            if "SKILL.md" not in files and f"{slug}.md" not in files:
                print(f"FAIL: {slug}: catalog entry needs SKILL.md or "
                      f"{slug}.md", file=sys.stderr)
                return 1
            digest = repr(sorted(files.items())).encode()
            planned.append((slug, src, files, hashlib.sha256(digest).hexdigest()[:12]))

    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    entries = []
    for slug, src, files, version in planned:
        for rel in files:
            dst = out / slug / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src / rel, dst)
        entries.append({"name": slug, "version": version, "files": sorted(files)})
        print(f"catalog: {slug} v{version} ({len(files)} file(s))")
    index = out / "index.json"
    index.write_text(json.dumps({"skills": entries}, indent=2) + "\n")
    print(f"catalog: {len(entries)} skill(s) -> {index}")
    print_next_steps(out)
    return 0


def print_next_steps(catalog_dir: Path) -> None:
    """Print copy-paste hosting/config guidance after a catalog run."""
    print("""
next steps:
  1. serve the catalog (any static HTTP server works), e.g.:
       python3 -m http.server 8000 --directory """ + str(catalog_dir) + """
  2. point the consumer project at it - add the URL to the "skills" array
     in its opencode.json(c) (entries from all discovered configs combine):
       {
         "skills": ["http://localhost:8000/"]
       }
  3. re-run this command after skill changes; content-hash versions
     make consumers refresh their cache automatically.""")


def cmd_uninstall(args, target) -> int:
    install_root = resolve_install_root(args, target)
    lockfile_path = target.lockfile_path(install_root)
    lock = load_lockfile(lockfile_path)
    slugs = (sorted(k for k in lock if k != "agents") if args.all_skills
             else list(args.slugs))
    if not slugs:
        print("nothing selected: give slug(s) or --all", file=sys.stderr)
        return 1
    unmanaged = [s for s in slugs if s not in lock]
    if unmanaged:
        print(f"FAIL: not installer-managed (left untouched): "
              f"{', '.join(unmanaged)}", file=sys.stderr)
        return 1
    if target.conflicts_only_selected:
        symlinks = [s for s in slugs if (install_root / s).is_symlink()]
        if symlinks:
            print("FAIL: managed skill destinations are symlinks: "
                  + ", ".join(symlinks), file=sys.stderr)
            return 1
    for slug in slugs:
        dst = install_root / slug
        target.permission_hook("uninstall", slug, {"dest": str(dst)})
        if dst.is_dir():
            shutil.rmtree(dst)
            print(f"removed: {dst}")
        else:
            print(f"removed: {dst} (directory already absent)")
        del lock[slug]
    save_lockfile(lockfile_path, lock)
    print(f"lockfile: {lockfile_path}")
    return 0


def now_utc() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    add_location_args(parser, top=True)
    add_config_arg(parser, top=True)
    parser.add_argument("--resolve-paths", action="store_true",
                        help="print resolved paths and exit 0 without installing")
    sub = parser.add_subparsers(dest="command")

    p_install = sub.add_parser("install", help="install skills by slug")
    p_install.add_argument("slugs", nargs="*", metavar="SLUG")
    p_install.add_argument("--subject", metavar="NAME",
                           help="install every skill of <NAME>-skills/")
    p_install.add_argument("--group", metavar="CLASSIFICATION",
                           help="install every skill with this taxonomy Classification")
    p_install.add_argument("--agent", action="store_true",
                           help="generate/update <subject>-mentor.md agent files "
                                "with skill permissions scoped to installed slugs")
    p_install.add_argument("--all", dest="all_skills", action="store_true",
                           help="install every skill of every subject area")
    p_install.add_argument("--with-deps", action="store_true",
                           help="add transitive Depends-on closure")
    p_install.add_argument("--force", action="store_true",
                           help="overwrite and adopt foreign target dirs")
    p_install.add_argument("--dry-run", action="store_true",
                           help="print planned actions, write nothing")
    add_location_args(p_install, top=False)

    p_list = sub.add_parser("list", help="catalog view from taxonomy.csv")
    p_list.add_argument("--subject", metavar="NAME")
    add_location_args(p_list, top=False)

    p_status = sub.add_parser("status",
                              help="report missing/drifted/outdated/up-to-date")
    add_location_args(p_status, top=False)

    p_update = sub.add_parser("update", help="re-copy outdated skills")
    p_update.add_argument("--force", action="store_true",
                          help="also re-copy drifted skills")
    p_update.add_argument("--dry-run", action="store_true",
                          help="print planned actions, write nothing")
    add_location_args(p_update, top=False)

    p_uninstall = sub.add_parser("uninstall", help="remove installer-managed skills")
    p_uninstall.add_argument("slugs", nargs="*", metavar="SLUG")
    p_uninstall.add_argument("--all", dest="all_skills", action="store_true",
                             help="remove every installer-managed skill")
    add_location_args(p_uninstall, top=False)

    p_catalog = sub.add_parser("catalog",
                               help="emit an OpenCode V2 HTTP catalog for hosting")
    p_catalog.add_argument("--out", metavar="DIR", default="dist/catalog",
                           help="output directory inside the repo (default: dist/catalog)")
    p_catalog.add_argument("--subject", metavar="NAME",
                           help="only this subject area")
    add_location_args(p_catalog, top=False)

    p_enable = sub.add_parser("enable",
                              help="zero-copy: add this checkout to the skills config")
    add_location_args(p_enable, top=False)
    add_config_arg(p_enable, top=False)

    p_disable = sub.add_parser("disable",
                               help="remove this checkout from the skills config")
    add_location_args(p_disable, top=False)
    add_config_arg(p_disable, top=False)

    p_gate = sub.add_parser(
        "gate",
        help="reconcile skill.use deny policies with taxonomy Status "
             "(non-ready slugs denied; enable/disable do this automatically)")
    add_location_args(p_gate, top=False)
    add_config_arg(p_gate, top=False)

    args = parser.parse_args()

    if args.use_global and args.project is not None:
        parser.error("--global and --project are mutually exclusive")

    try:
        target = get_target(args.target or "opencode")
    except KeyError:
        print(f"unknown target '{args.target}'; available targets: "
              f"{', '.join(target_names())}", file=sys.stderr)
        return 2

    if not target.supports_opencode_features:
        if args.command in {"enable", "disable", "gate", "catalog"}:
            parser.error(f"{args.command} is not supported for target {target.name}")
        if args.command == "install" and args.agent:
            parser.error(f"install --agent is not supported for target {target.name}")
        if args.config is not None:
            parser.error(f"--config is not supported for target {target.name}")

    if args.resolve_paths:
        global_root = target.resolve_location("global", args.home, args.project,
                                              os.getcwd(), os.environ)
        install_root = resolve_install_root(args, target)
        print(f"global root: {global_root}")
        print(f"project root: {target.project_base(args.project, os.getcwd())}")
        print(f"install root: {install_root}")
        print(f"lockfile: {target.lockfile_path(install_root)}")
        return 0

    catalog = load_catalog()
    if args.command == "install":
        return cmd_install(args, flatten(catalog), catalog, target)
    if args.command == "list":
        return cmd_list(args, catalog, target)
    if args.command == "status":
        return cmd_status(args, target)
    if args.command == "update":
        return cmd_update(args, target)
    if args.command == "uninstall":
        return cmd_uninstall(args, target)
    if args.command == "catalog":
        return cmd_catalog(args, catalog)
    if args.command == "enable":
        return cmd_enable(args, target, catalog)
    if args.command == "disable":
        return cmd_disable(args, target)
    if args.command == "gate":
        return cmd_gate(args, target)

    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
