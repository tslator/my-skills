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
  Pre-flight runs check_skills.py and refuses on failure. `--with-deps` adds
  the transitive closure over taxonomy `Depends-on` plus `see <slug>`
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
  only - hosting the directory is the user's responsibility.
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
                        help="consumer project root (default: cwd)")
    parser.add_argument("--global", dest="use_global", action="store_true",
                        default=d, help="install into the global skills root")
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
    """BFS closure over Depends-on and `see <slug>` refs.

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
        sees = re.findall(r"see ([a-z0-9-]+)", row.get("Brief description", ""))
        for dep in deps + [s for s in sees if s not in deps]:
            if dep in area_slugs and dep not in plan:
                reason[dep] = "dep of" if dep in deps else "see-ref in"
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
        dst = install_root / slug
        if not dst.is_dir():
            report[slug] = ("missing", "installed directory is gone")
            continue
        installed = hash_tree(dst)
        drifted = sorted(f for f, h in entry["files"].items()
                         if installed.get(f) != h)
        if drifted:
            report[slug] = ("drifted", ", ".join(drifted))
            continue
        if entry.get("source", "adopted") != "adopted":
            src = ROOT / entry["source"]
            source = hash_tree(src) if src.is_dir() else {}
            stale = sorted(f for f, h in entry["files"].items()
                           if source.get(f) != h)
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
    for slug in plan:
        subject, row = flat[slug]
        src = ROOT / f"{subject}-skills" / slug
        dst = install_root / slug
        if row["Status"].strip().lower() == "draft":
            drafts += 1
        verb = "would copy" if args.dry_run else ("adopt+copy" if slug in conflicts else "copy")
        print(f"{tag}{verb}: {src.relative_to(ROOT)}/ -> {dst}")
        target.permission_hook("install", slug, {"source": str(src), "dest": str(dst)})
        if not args.dry_run:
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

    if not args.dry_run:
        save_lockfile(lockfile_path, lock)
        print(f"lockfile: {lockfile_path}")

    if drafts:
        print(f"warning: installed {drafts} draft skill(s)")
    return 0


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
    return 0


def cmd_uninstall(args, target) -> int:
    install_root = resolve_install_root(args, target)
    lockfile_path = target.lockfile_path(install_root)
    lock = load_lockfile(lockfile_path)
    slugs = sorted(lock) if args.all_skills else list(args.slugs)
    if not slugs:
        print("nothing selected: give slug(s) or --all", file=sys.stderr)
        return 1
    unmanaged = [s for s in slugs if s not in lock]
    if unmanaged:
        print(f"FAIL: not installer-managed (left untouched): "
              f"{', '.join(unmanaged)}", file=sys.stderr)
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
    parser.add_argument("--resolve-paths", action="store_true",
                        help="print resolved paths and exit 0 without installing")
    sub = parser.add_subparsers(dest="command")

    p_install = sub.add_parser("install", help="install skills by slug")
    p_install.add_argument("slugs", nargs="*", metavar="SLUG")
    p_install.add_argument("--subject", metavar="NAME",
                           help="install every skill of <NAME>-skills/")
    p_install.add_argument("--group", metavar="CLASSIFICATION",
                           help="install every skill with this taxonomy Classification")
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

    args = parser.parse_args()

    try:
        target = get_target(args.target or "opencode")
    except KeyError:
        print(f"unknown target '{args.target}'; available targets: "
              f"{', '.join(target_names())}", file=sys.stderr)
        return 2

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

    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
