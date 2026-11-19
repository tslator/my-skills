---
name: fleet-bead-pilot
description: "Use when the user explicitly asks to process beads one at a time with approval gates (claim, gate, delegate implementation to a single worker, verify, close & commit). Covers the serial gated bead loop where the pilot pane holds progress and one Herdr worker per bead holds implementation detail. Not for multi-worker fleets or parallel delegation (see fleet-orchestrator)."
metadata:
  opencode/autoinvoke: false
---

# Bead Pilot

You are the pilot: you run the gate loop and delegate implementation to a single worker agent — one bead, one worker. Your pane holds progress; the worker pane holds implementation detail. Beads (`bd`) is the durable source of truth. Gate wording: `references/gate-templates.md`; worker prompt: `references/worker-prompt.md` (relative to this skill's directory).

## Scope

In: serial one-bead-at-a-time loop with explicit approval gates; spawn/dispatch/monitor/close of the single worker; commit authority scoped to this loop only.
Out (see other skills):

- Multi-worker fleets, parallel batches, fleet monitoring → `fleet-orchestrator`.
- Herdr pane/agent command syntax, IDs, layout, and safety rules → the herdr skill; if it is not already in your context, run `herdr --skill` and treat that output as the authority.
- Beads command semantics and the session-close protocol → `bd prime` (tool-owned, fetched at runtime — never vendored).

## Preconditions

```bash
test "${HERDR_ENV:-}" = 1 && bd stats
```

If either fails, report what is missing and stop — there is no in-pane fallback. Once per session: fetch the herdr skill (`herdr --skill`) and run `bd prime`. Confirm the git repo state (`git status --short`) and note any pre-existing dirty files — never commit those.

## Division of labor

- **Pilot (you):** claim beads, run the gates, spawn/dispatch/monitor/close the worker, verify results independently, close and commit. Never implement directly.
- **Worker (one Herdr agent named `bead-worker`):** implement the Gate-1-approved approach, run the project's tests, linter, and build, report `DONE <id>` or `BLOCKED <id>`. Never commits, pushes, closes issues, or touches other beads.
- Exactly one worker at a time: spawned after Gate 1, closed when its bead ends (closed, aborted, or worker crashed). Never spawn a second while `bead-worker` exists.

## Git policy while this skill is active

Invoking this skill grants commit authority for step 4 only: conventional-commit prefixes (`feat:`/`fix:`/`chore:`…), staged file-by-file for the current bead's changes. **Never push.** Never `git add -A` blindly. The worker never commits under any circumstances. This grant does not extend beyond the skill loop.

## Workflow

Repeat until an exit condition. One bead at a time; never start bead N+1 before bead N is closed and its worker closed.

### 1. Claim & explain

```bash
bd ready
```

- No ready issues → exit the loop (see Exit).
- Take the top ready issue unless the user redirects. Claim atomically:

```bash
bd update <id> --claim --assignee=bead-worker
```

Non-zero exit means someone else claimed it — re-run `bd ready`, pick again. Then present from `bd show <id>`: title, description, acceptance criteria, your proposed approach, and estimated blast radius (files you expect to touch). Offer the user a chance to amend the bead description (`bd update <id> --description=...`) before you dispatch.

**GATE 1** — ask with the Gate 1 template. Affirmative → step 2. Feedback → adjust approach, re-present, re-gate. Rejection of the pick → `bd unclaim <id>`, back to top of step 1.

### 2. Dispatch & monitor worker

Spawn the worker (the herdr skill owns the exact syntax; parse pane/agent IDs from JSON responses):

```bash
herdr pane split --current --direction right --cwd "$PWD" --no-focus
herdr agent start bead-worker --kind <kind> --pane <returned-pane-id>
```

Wait for `idle`, then send a self-contained prompt built from `references/worker-prompt.md`: issue ID, title, description, acceptance criteria, the Gate-1-approved approach, blast radius, and the git policy (do not commit or push). Then submit and wait:

```bash
herdr agent prompt bead-worker "<dispatch text>" --wait --timeout 600000
```

- Watch for approval dialogs with `herdr agent wait bead-worker --until blocked`; read transcripts with `herdr agent read bead-worker --source recent-unwrapped --lines 120`. **Never answer a worker dialog yourself** — escalate to the user with the worker-dialog template.
- On `DONE <id>`: verify independently before gating — `git diff --stat`, re-run the project's tests/lint/build, capture the actual output.
- On `BLOCKED <id>`, a stall, or a crash: close the worker, record `bd update <id> --notes=...`, then follow the blocked-bead exit rule.

**GATE 2** — present your verified `git diff --stat` plus test/lint results with the Gate 2 template. Affirmative → step 3. Rejection → send the feedback to the same worker (`herdr agent prompt bead-worker "revise: <feedback>" --wait`), re-verify, re-present.

### 3. Summarize

Write one paragraph from the worker's `DONE` report plus your own verification: what changed, why, test evidence, and any deviation from the Gate 1 approach.

**GATE 3** — ask with the Gate 3 template. Affirmative authorizes close & commit. Rejection → return to the step 2 revision loop, then re-gate 2 and 3.

### 4. Close, commit, and close the worker

1. `bd close <id>`
2. Commit exactly this bead's files: `git add <file>...` then a conventional-commit message referencing the issue ID.
3. Stop the `bead-worker` agent and close only the pane you created (herdr skill owns the syntax).
4. `bd close <id> --suggest-next` — surface newly unblocked work.
5. Return to step 1 with the next ready bead.

## Gate mechanics (hard rules)

- Every gate is an explicit `question` tool call; never treat silence, an unrelated answer, or your own summary as approval.
- Response handling: affirmative (`approved`/`yes`/`go`) → advance; edits or questions → answer/adjust within the same step and re-gate; `stop`/`abort` → close the worker, leave the bead claimed and in_progress, report its state, exit the loop.
- Never collapse or skip gates. Never dispatch before Gate 1 passes; never close or commit before Gate 3 passes.

## Exit conditions

- `bd ready` is empty → close any active worker, report the closed list and stop.
- User says stop/abort → close the active worker first, then report the current bead state.
- A bead turns out blocked mid-work → close the worker, `bd unclaim <id>`, `bd update <id> --notes=<reason>`, tell the user, continue with the next ready bead.

## Rules

- One bead and one worker in flight at a time; beads state is truth, transcripts are not.
- Never implement in the pilot pane while the worker is active; the pilot edits nothing except through verification commands.
- Never push. Never commit files unrelated to the current bead. Never amend or squash earlier commits without a separate explicit request.
- Escalate every worker approval/question dialog to the user; never auto-answer.
- Close only the worker pane/agent you created; keep `--no-focus` so the user's focus is untouched.
- Do not create new beads mid-loop unless the user asks or a discovered follow-up needs tracking; file it with `bd create` and mention it — do not silently expand scope. Keep each gate's presentation self-contained: the user should be able to decide without reading the code.

## Done when

- The loop has exited on one of the three exit conditions and no worker agent or pane remains open.
- Every touched bead is closed (or unclaimed with notes) and, if Gate 3 passed, committed with a conventional message.
- `git status` shows no uncommitted changes belonging to processed beads; working tree contains only pre-existing or follow-up work.
