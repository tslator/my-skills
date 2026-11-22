# Command Template

Template for every command in this repository. Copy the skeleton below into
`commands/<name>.md` (or `commands/<namespace>/<name>.md` for a namespaced
command) and fill in the body. Delete guidance comments (`> ...`).

Commands are vendored into opencode-container: the whole repo is cloned at the
pinned `vendor/my-skills.sha` and `commands/` is linked as
`/my-skills-commands/<name>`. The namespace (`my-skills-commands`) is set by
opencode-container's bootstrap — never by anything in this repo. Renaming it is
a one-line change over there, not here.

Conventions this template enforces:

- **Layout**: `commands/` at the repo root, spelled exactly `commands`
  (bootstrap skips linking when absent). Only `.md` files are discovered —
  keep the dir free of READMEs and assets; put docs in `docs/`.
- **Name = filename** (minus `.md`): lowercase-hyphen, no spaces.
  Subdirectories namespace with `/` (`team/audit.md` →
  `/my-skills-commands/team/audit`).
- **Frontmatter**: only `description`, `agent`, `model`
  (`provider/model[#variant]`), and `subagent: true|false`. The Markdown
  body is the prompt template — never put the template in frontmatter.
- **Arguments**: use `$ARGUMENTS` or `$1`/`$2` in the body. With no
  placeholder, args are appended after a blank line.
- **Shell blocks** `` !`cmd` `` run at command-eval time outside the
  permission flow — trusted, reviewed content only; never interpolate raw
  user args into them.
- **Plain files only**: no symlinks inside `commands/` (the directory itself
  arrives via one symlink; nested links add resolution ambiguity).
- **Disjoint trees**: never put a `SKILL.md` in `commands/`; it is not a
  skill directory and must not be referenced from the `skills` config array.

## Skeleton

```markdown
---
description: <one line shown in the command palette>
# agent: <optional — agent to run as>
# model: <optional — provider/model[#variant]>
# subagent: false  # optional — true to run as a subagent
---

<The prompt template. Address the agent directly; state the goal, the
decision rules, and hard prohibitions ("Never push.").>

Reference the user's input with $ARGUMENTS (all args) or $1 / $2 (positional).
> ...delete this comment; a body with no placeholder gets args appended
> after a blank line instead.
```

## Checklist per new command

1. Create `commands/<name>.md` from the skeleton; frontmatter limited to the
   four allowed fields.
2. Name collision-checked against user-global commands if it matters (path
   collision is impossible; project commands may still override).
3. Any `` !`cmd` `` block reviewed; no untrusted `$ARGUMENTS` inside it.
4. Validate: `python scripts/check_commands.py`.
5. After merge: `MY_SKILLS_REPO=… bin/oc-dev skills-bump && bin/oc-dev skills`,
   then rebuild the image.
