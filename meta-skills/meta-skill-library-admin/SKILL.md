---
name: meta-skill-library-admin
description: Use when the user wants to choose, enable, disable, or audit which library skills are active globally or for one project. Covers workflow/stack interview, taxonomy slug resolution with dependency closure, config diff preview, and global vs project enablement writes. Not for authoring or editing skills themselves (library root SKILL_TEMPLATE.md).
---

# Skill Library Administration

## Scope
In: interviewing for workflow and stack, resolving taxonomy slugs with
`Depends-on` closure, previewing config changes, writing global vs project
skill enablement, verifying it took effect.
Out (see other skills): skill authoring → library root
`SKILL_TEMPLATE.md`; PRD interpretation → `meta-skill-eng-brief`; HTTP
catalog hosting → `catalog` subcommand in `scripts/install_skills.py
--help`.

## Locating the library and its config
- **In the opencode-container image**: library at `/opt/my-skills` (stable
  symlink `/opt/skills`), installer at `/opt/my-skills/scripts/install_skills.py`,
  global config at `/app/.config/opencode/opencode.json`. Run the installer as
  `python3 <path>` directly — no shell scripts, no network.
- **On a host checkout**: library root = the checkout; global config =
  `~/.config/opencode/opencode.json` (or `$XDG_CONFIG_HOME/opencode/opencode.json`).
- The library is read-only content. Never edit skill files or taxonomy;
  enablement lives only in config.

## Config model
- OpenCode's `skills` array (`opencode.json`) lists directories to discover
  skills from. A subject entry `<root>/<subject>-skills` enables every skill
  in that area; a slug entry `<root>/<subject>-skills/<slug>` enables one.
- **Layering**: global config holds how-you-work skills (workflow,
  orchestration, this skill); project config (`<project>/opencode.json` or
  `<project>/.opencode/opencode.json`) holds language/domain skills.
  Project entries append to global ones — both layers are active together.
- The config watcher picks up edits within seconds; no restart needed.
- Unknown paths are ignored with a warning, so typos degrade safely — but
  always verify (Workflow step 6) rather than assume.
- `enable`/`disable` automatically maintain `skill.use` deny policies for
  taxonomy entries whose Status is not `ready`; never hand-write those
  statements. `gate` re-syncs them after taxonomy status changes.

## Workflow
1. **Interview**: read every `<subject>-skills/taxonomy.csv` (columns:
   Classification, Skill, Slug, Status, Depends-on, Brief description).
   **Brief pre-check**: if the project has `docs/eng-brief.md`, derive the
   stack, constraints, and layering hints from its sections 2–4 and reduce
   the interview to one confirmation pass over the derived picture — never
   re-ask what the brief already confirms. Otherwise ask what the user's
   day-to-day workflow needs (→ global layer) and what the current
   project's stack is (→ project layer). Infer from the repo when
   possible; ask only what cannot be inferred. Check the domain fit
   before resolving: a project with no browser UI (e.g. a serverless game)
   needs no web-frontend skills at all, not even the decision-layer ones.
2. **Resolve**: pick slugs from the Brief description column, then expand
   transitively along `Depends-on` (true prerequisites only) until the set
   is closed. `Depends-on` never contains routing references — `see <slug>`
   pointers in descriptions are "not for that topic" signposts, not
   dependencies: offer cross-referenced siblings as suggestions in the
   preview, never auto-enable them. Include only Status `ready` skills
   unless the user explicitly accepts `draft`; never reference `planned`
   (no directory exists).
3. **Choose layer**: how-you-work skills → global; stack-specific skills →
   the project config.
4. **Preview**: show the target file, the entries to add or remove, and the
   resulting `skills` array. When a brief exists, cite its requirement IDs
   as the evidence line for each proposed slug. Get explicit confirmation
   before writing.
5. **Write**:
   - Whole-area enable/disable: `python3 <root>/scripts/install_skills.py
     enable|disable --project <dir>` (project) or
     `--config <global-config-file>` (global fixed-path target).
   - Curated per-slug selection: edit the `skills` array directly, one slug
     path per selected skill, preserving comments and unrelated keys.
6. **Verify**: re-read the config; confirm each referenced path contains a
   `SKILL.md`; confirm the newly enabled skills now appear in the agent's
   own skill list.

## Rules
- If `docs/eng-brief.md` exists, it is the source of truth for stack and
  constraints; conflicts between brief and repo state are surfaced as
  questions, never resolved silently.
- Never enable `draft` or `planned` skills without explicit user approval.
- Never reference skill paths outside the library root.
- Never rewrite a whole config file; preserve comments and unrelated keys
  (configs are JSONC).
- Prefer subject-level enablement when the user wants a whole area; use
  per-slug entries only for a curated selection.
- `Depends-on` lists prerequisites, not related topics: expand closure only
  along `Depends-on`; cross-referenced siblings (`see <slug>`) are
  suggestions for the preview, never auto-enabled.
- From the container host, `opencode-container skills <args...>` runs the
  same installer in a one-shot container; inside a session use the installer
  directly.

## Done when
- Every requested slug (plus its `Depends-on` prerequisite closure) appears
  exactly once in the right layer's `skills` array, and no skill was enabled
  solely because a description mentioned it.
- The config still parses as JSONC and unrelated keys and comments are intact.
- Each referenced path resolves to a directory containing `SKILL.md`, and
  the enabled skills are visible in the current session's skill list.
