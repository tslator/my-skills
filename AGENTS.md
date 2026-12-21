# Agent Instructions

This project uses **bd** (beads) for issue tracking. Run `bd prime` for full workflow context.

> **Architecture in one line:** Issues live in a local Dolt database
> (`.beads/dolt/`); cross-machine sync uses `bd dolt push/pull` (a
> git-compatible protocol), stored under `refs/dolt/data` on your git
> remote — separate from `refs/heads/*` where your code lives.
> `.beads/issues.jsonl` is a passive export, not the wire protocol.
>
> See [sync-concepts](https://github.com/gastownhall/beads/blob/main/docs/core-concepts/sync-concepts.md)
> for the one-screen overview and anti-patterns (don't treat JSONL as the
> source of truth; don't `bd import` during normal operation; don't
> reach for third-party Dolt hosting before trying the default).

## Quick Reference

```bash
bd ready              # Find available work
bd show <id>          # View issue details
bd update <id> --claim  # Claim work atomically
bd close <id>         # Complete work
bd dolt push          # Push beads data to remote
```

## Skill Authoring Conventions

All skills live in `<subject>-skills/<slug>/SKILL.md` (one folder per subject area, e.g. `python-skills/`, `rust-skills/`, `learning-skills/`) and must be created from `SKILL_TEMPLATE.md`. Each subject area keeps its inventory of planned and existing skills in `<subject>-skills/taxonomy.csv` (e.g. `python-skills/taxonomy.csv`).

- **Slug**: kebab-case directory name prefixed with the subject (`python-` inside `python-skills/`, `rust-` inside `rust-skills/`, …), derived from the taxonomy `Skill` column. Drop a redundant leading subject word when building the rest of the slug (`Python language practices` → `python-language-practices`). The frontmatter `name` must equal the directory name.
- **Description formula** (drives skill selection; every skill's frontmatter `description` must follow it):
  `Use when <trigger>. Covers <X, Y>. Not for <Z> (see <skill-slug>).`
  Every "Not for" clause names the skill that owns the excluded concern, so adjacent skills never double-trigger.
- **`Depends-on` means prerequisite, not related topic**: only list a slug when the skill is incomplete or misleading without it (orchestrators composing sub-skills are the usual case). `Not for … (see …)` references are routing pointers and must never be copied into `Depends-on`.
- **Cross-references**: always by slug, never by prose.
- **Length**: 60–120 lines per skill; split (and link both ways) before exceeding. Mark orchestrators as specified in `SKILL_TEMPLATE.md` to exempt them from length and selected description checks.

## Command Authoring Conventions

Commands are the second artifact type in this repo and are vendored into
opencode-container alongside skills: the whole repository is cloned at the
pinned `vendor/my-skills.sha`, and a top-level `commands/` directory is linked
as `/my-skills-commands/<name>`. Create every command from `COMMAND_TEMPLATE.md`.

- **`commands/` at the repo root, spelled exactly `commands`**: the name is the
  interface. Container-side bootstrap skips linking when the directory is
  absent, so it must exist in the tree.
- **Disjoint from skill trees**: `commands/` is not a skill directory. Never put
  a `SKILL.md` inside it, and never add it to the `skills` config array in
  `opencode.json`. Only `.md` files are discovered as commands — keep the
  directory free of READMEs and assets, and use plain files, not symlinks.
- **Frontmatter limited to four fields**: `description`, `agent`, `model`
  (`provider/model[#variant]`), `subagent: true|false`. The Markdown body is
  the prompt template; arguments come from `$ARGUMENTS` or `$1`/`$2`.
- **Validate before merge**: `python scripts/check_commands.py` (skills remain
  covered by `python scripts/check_skills.py`). After merge, bump and rebuild
  on the container side: `MY_SKILLS_REPO=… bin/oc-dev skills-bump && bin/oc-dev skills`.

## Non-Interactive Shell Commands

**ALWAYS use non-interactive flags** with file operations to avoid hanging on confirmation prompts.

Shell commands like `cp`, `mv`, and `rm` may be aliased to include `-i` (interactive) mode on some systems, causing the agent to hang indefinitely waiting for y/n input.

**Use these forms instead:**
```bash
# Force overwrite without prompting
cp -f source dest           # NOT: cp source dest
mv -f source dest           # NOT: mv source dest
rm -f file                  # NOT: rm file

# For recursive operations
rm -rf directory            # NOT: rm -r directory
cp -rf source dest          # NOT: cp -r source dest
```

**Other commands that may prompt:**
- `scp` - use `-o BatchMode=yes` for non-interactive
- `ssh` - use `-o BatchMode=yes` to fail instead of prompting
- `apt-get` - use `-y` flag
- `brew` - use `HOMEBREW_NO_AUTO_UPDATE=1` env var

<!-- BEGIN BEADS INTEGRATION v:1 profile:minimal hash:1105d646 -->
## Beads Issue Tracker

This project uses **bd (beads)** for issue tracking. Run `bd prime` to see full workflow context and commands.

### Quick Reference

```bash
bd ready              # Find available work
bd show <id>          # View issue details
bd update <id> --claim  # Claim work
bd close <id>         # Complete work
```

### Rules

- Use `bd` for ALL task tracking — do NOT use TodoWrite, TaskCreate, or markdown TODO lists
- Run `bd prime` for detailed command reference and session close protocol
- Use `bd remember` for persistent knowledge — do NOT use MEMORY.md files

**Architecture in one line:** issues live in a local Dolt DB; sync uses `refs/dolt/data` on your git remote; `.beads/issues.jsonl` is a passive export. See https://github.com/gastownhall/beads/blob/main/docs/core-concepts/sync-concepts.md for details and anti-patterns.

## Agent Context Profiles

The managed Beads block is task-tracking guidance, not permission to override repository, user, or orchestrator instructions.

- **Conservative (default)**: Use `bd` for task tracking. Do not run git commits, git pushes, or Dolt remote sync unless explicitly asked. At handoff, report changed files, validation, and suggested next commands.
- **Minimal**: Keep tool instruction files as pointers to `bd prime`; use the same conservative git policy unless active instructions say otherwise.
- **Team-maintainer**: Only when the repository explicitly opts in, agents may close beads, run quality gates, commit, and push as part of session close. A current "do not commit" or "do not push" instruction still wins.

## Session Completion

This protocol applies when ending a Beads implementation workflow. It is subordinate to explicit user, repository, and orchestrator instructions.

1. **File issues for remaining work** - Create beads for anything that needs follow-up
2. **Run quality gates** (if code changed) - Tests, linters, builds
3. **Update issue status** - Close finished work, update in-progress items
4. **Handle git/sync by active profile**:
   ```bash
   # Conservative/minimal/default: report status and proposed commands; wait for approval.
   git status

   # Team-maintainer opt-in only, unless current instructions forbid it:
   git pull --rebase
   git push
   git status
   ```
5. **Hand off** - Summarize changes, validation, issue status, and any blocked sync/commit/push step

**Critical rules:**
- Explicit user or orchestrator instructions override this Beads block.
- Do not commit or push without clear authority from the active profile or the current user request.
- If a required sync or push is blocked, stop and report the exact command and error.
<!-- END BEADS INTEGRATION -->

<!-- BEGIN BEADS CODEX SETUP: generated by bd setup codex -->
## Beads Issue Tracker

Use Beads (`bd`) for durable task tracking in repositories that include it. Use the `beads` skill at `.agents/skills/beads/SKILL.md` (project install) or `~/.agents/skills/beads/SKILL.md` (global install) for Beads workflow guidance, then use the `bd` CLI for issue operations.

### Quick Reference

```bash
bd ready                # Find available work
bd show <id>            # View issue details
bd update <id> --claim  # Claim work
bd close <id>           # Complete work
bd prime                # Refresh Beads context
```

### Rules

- Use `bd` for all task tracking; do not create markdown TODO lists.
- Run `bd prime` when Beads context is missing or stale. Codex 0.129.0+ can load Beads context automatically through native hooks; use `/hooks` to inspect or toggle them.
- Keep persistent project memory in Beads via `bd remember`; do not create ad hoc memory files.

**Architecture in one line:** issues live in a local Dolt DB; sync uses `refs/dolt/data` on your git remote; `.beads/issues.jsonl` is a passive export. See https://github.com/gastownhall/beads/blob/main/docs/core-concepts/sync-concepts.md for details and anti-patterns.
<!-- END BEADS CODEX SETUP -->
