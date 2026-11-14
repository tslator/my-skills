#!/usr/bin/env python3
"""Install skill folders into a global or project OpenCode skills root.

Location resolution (must match real OpenCode V2 behavior):

- global skills root: `--home <dir>` wins (root becomes
  `<dir>/.config/opencode/skills`), else `$XDG_CONFIG_HOME/opencode/skills`
  when XDG_CONFIG_HOME is set and absolute, else `$HOME/.config/opencode/skills`;
- project root: `--project <dir>` wins, else the current working directory;
  the project skills root is `<project-root>/.opencode/skills`;
- lockfile: always `<install-root>/.installed-skills.lock.json`, derived
  from the resolved install root, never hardcoded to `~`.

Commands:

- `install <slug>... [--subject X | --all] [--with-deps] [--global]
  [--force] [--dry-run]` - copy `<subject>-skills/<slug>/` directories
  (verbatim, directory form) into the install root. Selection is by slug(s),
  one whole subject area, or everything. Pre-flight runs check_skills.py
  and refuses on failure. `--with-deps` adds the transitive closure over
  taxonomy `Depends-on` plus `see <slug>` description references. Targets
  that exist but are not recorded in the lockfile are foreign: install
  aborts with a conflict list unless `--force` overwrites and adopts them.
- `list [--subject X]` - catalog view from taxonomy.csv.
- `--resolve-paths` (top-level) - print resolved paths and exit 0.

Installer-managed means recorded in the lockfile as
`slug -> {source, sha256 of SKILL.md}`.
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
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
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


def add_location_args(parser: argparse.ArgumentParser, top: bool) -> None:
    """Location flags, accepted at top level and inside subcommands.

    Subparser copies use SUPPRESS so an omitted flag keeps the top-level
    value instead of clobbering it with None.
    """
    d = None if top else argparse.SUPPRESS
    parser.add_argument("--home", metavar="DIR", default=d,
                        help="fake home root for global installs")
    parser.add_argument("--project", metavar="DIR", default=d,
                        help="consumer project root (default: cwd)")
    parser.add_argument("--global", dest="use_global", action="store_true",
                        default=d, help="install into the global skills root")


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
    """BFS closure over Depends-on and `see <slug>` refs; (plan, added reasons)."""
    plan = list(seeds)
    added: dict[str, str] = {}
    queue = list(seeds)
    while queue:
        slug = queue.pop(0)
        subject, row = flat[slug]
        area_slugs = {s for s, (sub, _) in flat.items() if sub == subject}
        deps = [d.strip() for d in row.get("Depends-on", "").split(";") if d.strip()]
        sees = re.findall(r"see ([a-z0-9-]+)", row.get("Brief description", ""))
        for dep in deps + [s for s in sees if s not in deps]:
            reason = "dep of" if dep in deps else "see-ref in"
            if dep in area_slugs and dep not in plan:
                added[dep] = f"{reason} {slug}"
                plan.append(dep)
                queue.append(dep)
    return plan, added


def load_lockfile(path: Path) -> dict:
    if path.is_file():
        return json.loads(path.read_text())
    return {}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cmd_list(args, catalog) -> int:
    subjects = [args.subject] if args.subject else sorted(catalog)
    for subject in subjects:
        if subject not in catalog:
            print(f"unknown subject '{subject}': no {subject}-skills/taxonomy.csv",
                  file=sys.stderr)
            return 1
        for slug, row in sorted(catalog[subject].items()):
            print(f"{slug}\t{row['Status'].strip()}\t{row['Skill'].strip()}")
    return 0


def cmd_install(args, flat, catalog) -> int:
    if args.all_skills:
        seeds = sorted(flat)
    elif args.subject:
        if args.subject not in catalog:
            print(f"unknown subject '{args.subject}': no "
                  f"{args.subject}-skills/taxonomy.csv", file=sys.stderr)
            return 1
        seeds = sorted(catalog[args.subject])
    elif args.slugs:
        unknown = [s for s in args.slugs if s not in flat]
        if unknown:
            print(f"unknown slug(s): {', '.join(unknown)}", file=sys.stderr)
            return 1
        seeds = list(args.slugs)
    else:
        print("nothing selected: give slug(s), --subject X, or --all", file=sys.stderr)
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

    global_root = resolve_global_root(args.home)
    project_root = resolve_project_root(args.project)
    install_root = global_root if args.use_global else project_root / ".opencode" / "skills"
    lockfile_path = install_root / LOCKFILE_NAME
    lock = load_lockfile(lockfile_path)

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
    for slug, reason in added.items():
        print(f"+ {slug} ({reason})")

    drafts = 0
    for slug in plan:
        subject, row = flat[slug]
        src = ROOT / f"{subject}-skills" / slug
        dst = install_root / slug
        if row["Status"].strip().lower() == "draft":
            drafts += 1
        verb = "would copy" if args.dry_run else ("adopt+copy" if slug in conflicts else "copy")
        print(f"{tag}{verb}: {src.relative_to(ROOT)}/ -> {dst}")
        if not args.dry_run:
            shutil.copytree(src, dst, dirs_exist_ok=True)
            lock[slug] = {"source": f"{subject}-skills/{slug}",
                          "sha256": sha256_file(dst / "SKILL.md")}

    if args.force and not args.dry_run:
        for c in conflicts:
            if c not in plan:  # foreign dir adopted as-is
                lock[c] = {"source": "adopted",
                           "sha256": sha256_file(install_root / c / "SKILL.md")}
                print(f"{tag}adopt: {install_root / c} (foreign, recorded in lockfile)")

    if not args.dry_run:
        install_root.mkdir(parents=True, exist_ok=True)
        lockfile_path.write_text(json.dumps(lock, indent=2, sort_keys=True) + "\n")
        print(f"lockfile: {lockfile_path}")

    if drafts:
        print(f"warning: installed {drafts} draft skill(s)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    add_location_args(parser, top=True)
    parser.add_argument("--resolve-paths", action="store_true",
                        help="print resolved paths and exit 0 without installing")
    sub = parser.add_subparsers(dest="command")

    p_install = sub.add_parser("install", help="install skills by slug")
    p_install.add_argument("slugs", nargs="*", metavar="SLUG")
    p_install.add_argument("--subject", metavar="NAME",
                           help="install every skill of <NAME>-skills/")
    p_install.add_argument("--all", dest="all_skills", action="store_true",
                           help="install every skill of every subject area")
    p_install.add_argument("--with-deps", action="store_true",
                           help="add transitive Depends-on / see-ref closure")
    p_install.add_argument("--force", action="store_true",
                           help="overwrite and adopt foreign target dirs")
    p_install.add_argument("--dry-run", action="store_true",
                           help="print planned actions, write nothing")
    add_location_args(p_install, top=False)

    p_list = sub.add_parser("list", help="catalog view from taxonomy.csv")
    p_list.add_argument("--subject", metavar="NAME")
    add_location_args(p_list, top=False)

    args = parser.parse_args()

    if args.resolve_paths:
        global_root = resolve_global_root(args.home)
        project_root = resolve_project_root(args.project)
        install_root = (global_root if args.use_global
                        else project_root / ".opencode" / "skills")
        print(f"global root: {global_root}")
        print(f"project root: {project_root}")
        print(f"install root: {install_root}")
        print(f"lockfile: {install_root / LOCKFILE_NAME}")
        return 0

    catalog = load_catalog()
    if args.command == "install":
        return cmd_install(args, flatten(catalog), catalog)
    if args.command == "list":
        return cmd_list(args, catalog)

    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
