# Plan — Integrate `commands/` tree for opencode-container vendoring

Source: contract provided by the opencode-container folks (2026-11-22).
Upstream repo (`tslator/my-skills` or `$MY_SKILLS_REPO`) is cloned whole at the
pinned `vendor/my-skills.sha` by `oc-dev skills`; a top-level `commands/` dir
flows through automatically and is linked as `/my-skills-commands/<name>`.

Scope: repo-side changes only. No changes to the vendor pipeline, Dockerfile,
`opencode.json`, `SKILL_TEMPLATE.md`, `scripts/check_skills.py`, or taxonomy
CSVs. Namespacing (`my-skills-commands`) is owned by opencode-container's
bootstrap, never by anything in this repo.

---

## The contract (hard requirements)

1. `commands/` at the repo root, spelled exactly `commands` — bootstrap skips
   linking when absent, so it must exist in the tree.
2. Only `.md` files are discovered as commands. Keep the dir free of READMEs
   and assets; put docs elsewhere.
3. Filename = command name (minus `.md`). Lowercase-hyphen names, no spaces.
   Subdirectories namespace with `/` (`team/audit.md` → `/my-skills-commands/team/audit`).
4. Frontmatter limited to exactly: `description`, `agent`,
   `model` (`provider/model[#variant]`), `subagent: true|false`. The Markdown
   body is the prompt template; never put the template in frontmatter.
5. Arguments via `$ARGUMENTS` or `$1`/`$2` in the body. No placeholder → args
   are appended after a blank line.
6. Shell blocks `` !`cmd` `` are allowed but run at command-eval time outside
   the permission flow — trusted, reviewed content only; never interpolate raw
   user args into them.
7. No symlinks inside `commands/` — plain files only.
8. No `SKILL.md` in `commands/` — skill trees and the command tree are
   disjoint; `commands/` must never appear in the `skills` config array.

Post-merge (container side): `MY_SKILLS_REPO=… bin/oc-dev skills-bump &&
bin/oc-dev skills`, then rebuild the image.

## Decisions

- **Seed content**: minimal placeholder only — a single real, usable
  `commands/commit.md` (conventional-commit flow) so the tree is never an
  empty directory that tempts a README drop.
- **Validation**: separate `scripts/check_commands.py`, not an extension of
  `check_skills.py` — mirrors the disjoint-trees rule.

## Work items

### 1. `commands/commit.md` (new)

```markdown
---
description: Stage and commit changes with a conventional message
---

Review `git status` and `git diff`, then create a conventional commit
(type: subject ≤72 chars) for $ARGUMENTS. Never push.
```

Satisfies requirement 1 (dir exists) with the smallest useful footprint. No
README, no symlinks, no `SKILL.md`.

### 2. `COMMAND_TEMPLATE.md` (new, repo root)

Parallel to `SKILL_TEMPLATE.md`. Contents:

- Skeleton with the four allowed frontmatter fields and a body template using
  `$ARGUMENTS` / `$1`/`$2`.
- Naming rules: lowercase-hyphen filename = command name; subdirs namespace
  with `/`; no spaces.
- Prohibitions: non-`.md` files, `SKILL.md`, symlinks inside `commands/`.
- Shell-block policy: `` !`cmd` `` only for trusted reviewed content, never
  interpolating raw args.
- Upstream-side checklist: author → `scripts/check_commands.py` → merge →
  `MY_SKILLS_REPO=… bin/oc-dev skills-bump && bin/oc-dev skills` → rebuild.
- Note that the link name (`my-skills-commands`) is set in opencode-container's
  bootstrap, never in my-skills.

### 3. `scripts/check_commands.py` (new)

Standalone validator over `commands/`; sibling style to `check_skills.py`
without sharing code. Checks:

- Only `.md` files anywhere under the tree; reject `SKILL.md` with its own
  explicit error message.
- No symlinks (directory or file).
- Every path segment matches `^[a-z0-9]+(-[a-z0-9]+)*$`.
- Frontmatter parses; keys ⊆ {`description`, `agent`, `model`, `subagent`};
  `subagent` is a bool; `model` matches `^[^/]+/[^/#]+(#.+)?$`.
- Warn (not fail) when the body has no `$ARGUMENTS`/`$1` placeholder
  (append-after-blank-line is legal).
- Exit nonzero on any error.

### 4. `AGENTS.md` (modify)

New "Command Authoring Conventions" section after the skill one: pointer to
`COMMAND_TEMPLATE.md`, the disjoint-trees rule (`commands/` never in the
`skills` config array), the four-field frontmatter whitelist, and the
post-merge bump/rebuild step. Keep terse; contract-duplicating detail lives in
the template.

## Validation

- `python scripts/check_commands.py` passes on the new tree.
- `python scripts/check_skills.py` still passes (disjointness doesn't disturb
  skill gating).
- Sanity: `find commands -type l` empty; `find commands ! -name '*.md' ! -type d` empty.
