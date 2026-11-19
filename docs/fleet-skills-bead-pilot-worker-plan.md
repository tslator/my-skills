# Plan: single-worker delegation for `fleet-bead-pilot`

`fleet-bead-pilot` implements every bead in its own pane, so the pilot's
context fills with file reads, edits, and test output. `fleet-orchestrator`
avoids this by pushing implementation to Herdr worker panes. Apply the same
pattern to the pilot: the **pilot pane holds progress and gates**, a single
**worker pane holds implementation details**. One bead → one worker; the worker
is spawned after Gate 1 and closed when the bead is closed.

Locked decisions:

- **Herdr is a hard prerequisite** (`HERDR_ENV=1`); if absent, report what is
  missing and stop (same as `fleet-orchestrator`). No in-pane fallback path.
- **The worker never commits, pushes, or closes issues.** The pilot keeps
  commit authority for after Gate 3 only.

## Division of labor

- **Pilot pane:** gate loop, `bd` claims, worker spawn/dispatch/monitor/close,
  independent verification (`git diff --stat`, re-run tests), close & commit.
  Never implements directly.
- **Worker (one Herdr pane, deterministic name `bead-worker`):** implements
  the Gate-1-approved approach, runs tests/lint/build, reports
  `DONE <id>` / `BLOCKED <id>` with summary, changed files, and exact test
  commands + results.
- **One-worker invariant:** check `bead-worker` does not already exist before
  spawning; close the worker at the end of every bead (or on abort/crash), so
  at most one worker exists at any time.

## File changes

### 1. `fleet-skills/fleet-bead-pilot/SKILL.md` (rewrite, keep 60–120 lines)

- Frontmatter description: mention delegation to a single worker agent;
  reword the "Not for" clause to multi-worker fleets → `fleet-orchestrator`.
- Preconditions: `test "${HERDR_ENV:-}" = 1 && bd stats`; once per session
  fetch the herdr skill via `herdr --skill` (tool-owned, never vendored) and
  run `bd prime`.
- New **Division of labor** section (pilot vs worker, as above). Claim with
  `bd update <id> --claim --assignee=bead-worker`.
- Step 2 rewritten as **Dispatch & monitor worker**:
  - `herdr pane split --current --direction right --cwd "$PWD" --no-focus`
    → `herdr agent start bead-worker --kind <kind> --pane <id>` → wait idle →
    `herdr agent prompt bead-worker "<template>" --wait --timeout 600000`.
  - Prompt built from the new worker template, including the Gate-1-approved
    approach and blast radius.
  - Monitor: escalate worker approval/question dialogs to the user; on stall
    or crash, close the worker and follow the blocked-bead path.
  - Gate 2 revision loop = another `herdr agent prompt` to the *same* worker;
    pilot re-verifies before re-presenting Gate 2.
  - Pilot verifies independently (`git diff --stat`, re-run tests) before
    presenting Gate 2.
- Step 4: after `bd close` + commit, close the worker agent and its pane
  before looping to the next bead.
- Hard rules added: exactly one worker pane at a time; never answer a worker
  dialog yourself; close the worker on stop/abort; close only panes you
  created; keep `--no-focus`.
- Exit conditions / "Done when": updated so no worker pane remains in any
  exit path.

### 2. New `fleet-skills/fleet-bead-pilot/references/worker-prompt.md`

- Single-worker dispatch template adapted from `fleet-orchestrator`'s:
  issue ID/title/description/acceptance criteria, working dir, AGENTS.md and
  `bd prime` convention note, **git policy: do not commit or push**, the
  Gate-1-approved approach + blast radius, and the `DONE`/`BLOCKED` report
  format (summary + changed files + exact test commands and results).
- Notes: prompt must be self-contained; malformed report → read the
  transcript, classify DONE/BLOCKED yourself, note with
  `bd update <id> --notes=...`.

### 3. `fleet-skills/fleet-bead-pilot/references/gate-templates.md`

- Add a **worker-dialog escalation** template (agent name, dialog text,
  options — the user decides).
- Note on Gate 2: evidence is the pilot's own verification of the worker's
  output, not the worker's claims alone.

### 4. `fleet-skills/taxonomy.csv`

- Update the Bead pilot row: description mentions the single-worker Herdr
  delegation and the Herdr prerequisite.

## Validation

- `python3 scripts/check_skills.py` passes.
- SKILL.md stays within 60–120 lines; cross-references by slug only.
- Manual read-through: every exit path closes the worker; gates unchanged in
  authority (Gate 3 still the only commit trigger).

## Context-reduction effect

The pilot transcript retains only: `bd` state, the Gate-1 approach, the
dispatch prompt, the worker's final report, and the pilot's verification
summary. All file reads, edits, and test chatter live in the worker pane,
which is destroyed after each bead.
