---
name: fleet-bead-pilot
description: "Use when the user explicitly asks to process beads one at a time with approval gates (claim, gate, delegate implementation to a single worker, verify, close, and optionally commit). Covers the serial gated bead loop where the pilot pane holds progress and one Herdr worker per bead holds implementation detail. Not for multi-worker fleets or parallel delegation (see fleet-orchestrator)."
disable-model-invocation: true
metadata:
  opencode/autoinvoke: false
---

# Bead Pilot
You are the pilot: you run the gate loop and delegate implementation to a single worker agent — one bead, one worker. Your pane holds progress; the worker pane holds implementation detail. Beads (`bd`) is the durable source of truth. Gate wording: `references/gate-templates.md`; worker prompt: `references/worker-prompt.md` (relative to this skill's directory).

## Scope
In: serial one-bead-at-a-time loop with explicit approval gates; spawn/dispatch/monitor/close of the single worker; commit authority scoped to this loop only.
Out (see other skills):

- Multi-worker fleets, parallel batches, fleet monitoring → `fleet-orchestrator`; review-fleet loops with reviewer/resolver/admin sessions → `fleet-review-trio`.
- Herdr pane/tab/agent command syntax, IDs, layout, and safety rules → the herdr skill; if it is not already in your context, run `herdr --skill` and treat that output as the authority.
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
Invocation grants no commit authority. Before Gate 1, state **conservative**
(close after verification; uncommitted changes) or **commit-enabled** (explicitly
permitted by the user/repository). Stage issue files only; never push, use
`git add -A`, or let the worker commit.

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
Spawn the worker with the per-mode flow in `references/placement.md`, using the herdr skill's pane/tab/agent commands (it owns the exact syntax; parse pane/agent/tab IDs from its JSON responses). Choose placement once per session with the `question` tool — `sibling` (default: a pane in your tab) or `tab-per-bead` (a new tab labelled with the bead); skip the question if the user already stated a preference.

A fresh opencode worker inherits `default_agent`, which may be Plan (read-only), and its session is created only on the first message. Force Build before dispatch: note the newest `created` timestamp from `opencode api get /api/session`, send a warm-up prompt ("Reply with exactly: OK") and wait for `idle`; the worker's session is then the newest one after that watermark. Switch and verify:

```bash
opencode api post /api/session/<id>/agent -d '{"agent":"build"}'
opencode api get /api/session/<id>    # must show "agent":"build"
```

If verification fails, do not dispatch; close the worker and report.

Wait for `idle`, then send a self-contained prompt built from `references/worker-prompt.md`: issue ID, title, description, acceptance criteria, the Gate-1-approved approach, blast radius, and the git policy (do not commit or push). Then submit it with the herdr skill's prompt-and-wait command.

- Watch for approval dialogs and read transcripts with the herdr skill's wait and read commands. **Never answer a worker dialog yourself** — escalate to the user with the worker-dialog template.
- On `DONE <id>`: verify independently before gating — `git diff --stat`, re-run the project's tests/lint/build, capture the actual output.
- On `BLOCKED`, stall, or crash: close the worker and record notes. Unclaim only
  if no owned changes exist; otherwise retain `in_progress`/claim and record
  every partial file or failed commit for cleanup/handoff.

**GATE 2** — present your verified `git diff --stat` plus test/lint results with the Gate 2 template. Affirmative → step 3. Rejection → send the feedback to the same worker as a `revise: <feedback>` prompt via the herdr skill's send-prompt operation (wait for the reply), re-verify, re-present.

### 3. Summarize

Write one paragraph from the worker's `DONE` report plus your own verification: what changed, why, test evidence, and any deviation from the Gate 1 approach.

**GATE 3** — Gate 3 approval authorizes conservative close or one listed commit.
Rejection → revise, then re-gate 2 and 3.

### 4. Complete the transition and close the worker

1. Commit first in commit-enabled mode. Failure leaves bead, claim, files, and
   worker available for repair; report it and re-enter revision.
2. After verification and any required commit success, run `bd close <id>` once.
   Close failure preserves bead/claim/workspace and is reported, not completion.
3. Stop only `bead-worker` and its pane; in `tab-per-bead` mode rename its tab to the outcome (`✅`/`⛔ <id>`) first, then close the tab. Inspect ready work after the loop gate.

## Gate mechanics (hard rules)
- Every gate is an explicit `question` tool call; never treat silence, an unrelated answer, or your own summary as approval.
- `stop`/`abort` closes the worker, leaves the bead open, retains a claim when
  partial work needs handoff, and reports every file/commit state before exit.
- Never collapse or skip gates. Never dispatch before Gate 1 passes; never close or commit before Gate 3 passes.

## Exit conditions
- `bd ready` is empty → close any active worker, report the closed list and stop.
- User says stop/abort → close the active worker first, then report the current bead state.
- Blocked mid-work → close worker, record reason, and unclaim only a clean
  workspace. Continue other work only if shared files are safe.

## Rules
- One bead and one worker in flight at a time; beads state is truth, transcripts are not.
- Never implement in the pilot pane while the worker is active; the pilot edits nothing except through verification commands.
- Never push. Never commit files unrelated to the current bead. Never amend or squash earlier commits without a separate explicit request.
- Escalate every worker approval/question dialog to the user; never auto-answer.
- Close only the worker tab/pane/agent you created; keep `--no-focus` so the user's focus is untouched. Create tabs only in a user-chosen `tab-per-bead` mode; `sibling` is the default.
- Do not create new beads mid-loop unless the user asks or a discovered follow-up needs tracking; file it with `bd create` and mention it — do not silently expand scope. Keep each gate's presentation self-contained: the user should be able to decide without reading the code.

## Done when
- The loop has exited on one of the three exit conditions and no worker tab, pane, or agent remains open.
- Every touched bead is closed once or open with explicit claim/workspace state;
  commit-enabled beads close only after a successful verified conventional commit.
- `git status` matches the declared mode: commit-enabled beads have clean owned
  commits; conservative beads list their intentional uncommitted files.
