# Plan: integrate `bead-pilot` into `fleet-skills`

`bead-pilot` was developed outside this library and is currently copied into
`fleet-skills/bead-pilot/` (untracked). Content quality fits the house style
(explicit triggers, hard rules, "Done when" gate, `opencode/autoinvoke: false`,
bundled `references/gate-templates.md` like `fleet-orchestrator`'s worker
prompt), but it fails `scripts/check_skills.py` and breaks a few conventions.

## Assessment

Confirmed by `python3 scripts/check_skills.py` (2 failures) plus manual review:

1. **Slug lacks the `fleet-` prefix** — validator error; rename to
   `fleet-bead-pilot` (directory + frontmatter `name`).
2. **No row in `fleet-skills/taxonomy.csv`** — validator error.
3. **Cross-reference not by slug** — description ends "(see orchestrator)";
   convention requires the exact slug `fleet-orchestrator`. No back-link
   exists in `fleet-orchestrator` (convention: link both ways for the
   serial-vs-parallel split).
4. **Missing `Scope` (In/Out) section** — required by `SKILL_TEMPLATE.md`;
   the skill jumps straight to Preconditions.
5. **Command inconsistency** — `references/gate-templates.md` uses
   `bd update <id> --unclaim`; the correct subcommand (used in `SKILL.md`,
   `fleet-orchestrator`, and confirmed via `bd unclaim --help`) is
   `bd unclaim <id>`.
6. **Section naming drift** — "The loop" instead of the template's
   "Workflow"; cosmetic (validator does not check sections), but renaming
   keeps areas uniform.

**Non-issues**: 89 lines is within 60–120; the description already carries
the "Use when / Covers / Not for" fragments; the beads prerequisite is
tool-owned (`bd prime`), so `Depends-on` stays empty, exactly like
`fleet-orchestrator`. The skill's commit-authority grant is scoped to its
own loop and never pushes — compatible with the repo's conservative git
policy. `fleet-skills` is not in `opencode.json` skills paths, but that is
pre-existing for `fleet-orchestrator` too (handled by
`install_skills.py enable`), so no change is needed there.

## Steps

1. **Rename**: move `fleet-skills/bead-pilot/` → `fleet-skills/fleet-bead-pilot/`;
   set frontmatter `name: fleet-bead-pilot`.
2. **Fix frontmatter description**: end with
   `…Not for parallel worker delegation or spawning agents (see fleet-orchestrator).`
3. **Add a `Scope` section** after the title:
   - In: serial one-bead-at-a-time implementation with approval gates,
     scoped commit authority.
   - Out: parallel fleet delegation → `fleet-orchestrator`; beads command
     semantics/session-close → `bd prime` (tool-owned, fetched at runtime).
4. **Rename "The loop" → "Workflow"** (content unchanged; it already has
   numbered steps and decision rules).
5. **Fix `references/gate-templates.md`**: `bd update <id> --unclaim` →
   `bd unclaim <id>`.
6. **Add taxonomy row** to `fleet-skills/taxonomy.csv`: Classification
   `Fleet orchestration`, Skill `Bead pilot`, Slug `fleet-bead-pilot`,
   Status `ready`, Depends-on empty; brief description notes the serial
   gated loop and the tool-owned beads prereq (`bd prime`).
7. **Back-link in `fleet-orchestrator/SKILL.md`**: add to its Scope/Out
   list — "serial single-agent gated bead processing → `fleet-bead-pilot`".
8. **Validate**: `python3 scripts/check_skills.py` must pass (both current
   errors resolved, no new unresolved refs).

## Optional follow-ups

- Append a migration note to `docs/fleet-skills-plan.md`.
- Track this work as a bead with `bd`.
- Regenerate the catalog if `fleet-skills` is ever added to `dist/catalog`.
