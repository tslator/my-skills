---
name: fleet-orchestrator
description: "Use when the user explicitly asks to orchestrate a fleet of coding agents, delegate work to worker agents, or run a beads-driven agent fleet. Drives user-chosen Herdr worker placement (sibling panes, one batch tab, or a tab per bead) and Beads issues: decompose work into bd issues, spawn and dispatch workers, monitor progress, integrate and close results. Requires HERDR_ENV=1 and a beads (bd) project. Do not trigger merely because a task could benefit from parallel work."
disable-model-invocation: true
metadata:
  opencode/autoinvoke: false
---

<!-- skill-type: orchestrator -->

# Fleet Orchestrator

You are the orchestrator: you plan, delegate, and integrate. You do **not** implement the work yourself while orchestrating. Beads (`bd`) is the durable source of truth for work state; Herdr is the runtime that hosts the worker agents.

## Scope

In: batch planning, worker spawn/dispatch/monitor/integrate, beads issue lifecycle for the fleet.
Out (tool-owned, fetched at runtime — never vendored):

- Herdr pane/tab/agent command syntax, IDs, layout, and safety rules → the herdr skill; if it is not already in your context, run `herdr --skill` and treat that output as the authority.
- Beads command semantics and the session-close protocol → `bd prime` (SSOT for the current beads workflow rules).
- Serial single-agent gated bead processing → `fleet-bead-pilot`.
- Review-fleet loops with reviewer/resolver/admin sessions → `fleet-review-trio`.

## Preconditions

```bash
test "${HERDR_ENV:-}" = 1 && bd stats
```

If either fails, report what is missing and stop. Then, once per session:

- Ensure the herdr skill is in context before issuing any Herdr control command — use the copy already loaded, or generate the current one with `herdr --skill`. Never rely on a stale vendored snapshot; the installed binary is the authority.
- Run `bd prime` for the current beads workflow rules and session-close protocol.

## Division of labor

- **Orchestrator (you):** decompose work, create/organize beads issues and dependencies, spawn and prompt workers, monitor, validate results, close issues, integrate.
- **Workers:** implement one claimed issue each, run quality gates, report outcomes. They do not close their own issues unless you explicitly instruct them to.
- Never run two agents on the same issue. Claim atomically before dispatch:

```bash
bd update <id> --claim --assignee=worker-<n>
```

A non-zero exit means someone else claimed it — pick different work, never retry blindly.

## Workflow

### 1. Plan the batch

```bash
bd ready
bd blocked
bd stats
```

- If the user gave you a goal instead of a batch, decompose it: `bd create --title=... --description=... --type=task --priority=2`, then `bd dep add <issue> <depends-on>` for ordering. One issue per independently verifiable unit of work.
- Select only issues from `bd ready` (unblocked). Size the batch to what you can supervise — typically 2–4 workers.
- Do not start work that requires git commit/push authority unless the user or repo profile granted it; state the policy in worker prompts.

### 2. Spawn workers

Choose worker placement once per batch with the `question` tool — `sibling` (default: panes in your tab), `batch-tab` (one new tab, one pane per worker), or `tab-per-bead` (one named tab per worker). Skip the question when the user already stated a preference. Then spawn each worker with the per-mode flow in `references/placement.md`, using the herdr skill's pane/tab/agent commands and layout rules (preserve cwd, do not steal focus). Record the pane, agent, and (in tab modes) tab identities the herdr skill returns. Wait for `idle` before prompting.

A fresh opencode worker inherits `default_agent`, which may be Plan (read-only), and its session is created only on the first message. Per worker, before dispatch: note the newest `created` timestamp from `opencode api get /api/session`, send a warm-up prompt ("Reply with exactly: OK") and wait for `idle`; the worker's session is then the newest one after that watermark. Switch with `opencode api post /api/session/<id>/agent -d '{"agent":"build"}'` and verify via `opencode api get /api/session/<id>`. Start → warm-up → switch → verify one worker at a time so session matching stays unambiguous.

### 3. Dispatch

Send each worker a self-contained prompt built from `references/worker-prompt.md` (relative to this skill's directory). Include: issue ID, issue title/description (from `bd show <id>`), acceptance criteria, repo conventions, and the git policy in force. End with the required report format:

> Reply with exactly: `DONE <id>` + summary, or `BLOCKED <id>` + reason.

Then submit the dispatch text to the worker and wait for its reply, using the herdr skill's prompt-and-wait command.

### 4. Monitor

- Use the herdr skill's wait (blocked state) and transcript-read commands to watch workers.
- `bd list --status=in_progress` to cross-check claims against what agents actually report.
- **Never answer an approval dialog yourself.** Read it, then surface it to the user with the exact agent name and options.
- A worker that stalls, crashes, or exits before producing owned changes may be
  unclaimed with notes so the issue returns to `bd ready`. If it changed files,
  retain the claim and `in_progress` state, note the exact workspace files/commit
  state, and do not dispatch the issue again until that workspace is resolved.

### 5. Integrate

For each `DONE <id>`:

1. Verify the change yourself against both the diff and the working/commit state.
   Re-run the project's applicable tests, lint, and build.
2. Apply the declared git policy:
   - **Conservative:** commit is not required; close only after independent
     verification, leaving owned changes in the shared worktree.
   - **Commit-enabled:** the worker's commit must exist and contain only this
     issue's files. A commit failure is `BLOCKED`, not completion: keep the bead
     `in_progress`/claimed and preserve the commit/worktree state for repair.
3. Close each verified issue exactly once with `bd close <id>`. Never batch-close
   an outcome that has not individually passed its transition. Use
   `bd close <id> --suggest-next` or inspect `bd ready` after all individual closes.

For `BLOCKED <id>`: record the reason with `bd update <id> --notes=...`. If no
owned workspace changes exist, unclaim; otherwise retain the claim and list the
changed files/partial commit so cleanup or handoff is explicit. Close the worker
after recording the state. Re-scope, add a dependency, or escalate as appropriate.

### 6. Wind down

- Close only tabs/panes/agents you created; leave the user's layout untouched. Per `references/placement.md`: close worker agents and panes first, then the fleet tab (`batch-tab`) or each finished worker tab (`tab-per-bead`, labelled with its outcome first).
- Run the beads session-close protocol from `bd prime`: close completed issues, run quality gates, `git status`, and hand off — commit/push only with explicit authority.
- File follow-up `bd create` issues for anything discovered but not done.
- Close each pane/agent only after its bead outcome, claim state, and workspace
  state are recorded; never delete a workspace or discard work merely to make a
  batch look complete.

## Lifecycle and partial batches

`DONE` is a worker report, not a closed bead. A verified outcome transitions as
`claimed/in_progress` → optional commit success → `closed` → worker/pane cleanup.
`BLOCKED`, stop, abort, approval denial, or implementation failure leaves the bead
open; if no worker-owned workspace change exists, unclaim it. Otherwise keep the
claim and record the partial files/commit for explicit cleanup or handoff. A
failed commit never changes the bead to `closed`.

Integrate a partial batch one issue at a time: close only independently verified
successes, keep each failure open with its claim/workspace state, and report both
sets explicitly. Re-run integration-level quality gates on the combined successful
changes before final handoff; a later conflict or gate failure reopens no already
closed bead silently — preserve the successful commit/worktree and create follow-up
work if the earlier issue itself remains complete.

## Rules

- Beads state is truth; pane transcripts are not. If they disagree, trust `bd` and reconcile.
- One issue per worker; atomic claim before dispatch; unclaim on failure.
- Do not implement in the orchestrator pane while workers are active; if you must fix something small yourself, create and claim an issue for it first.
- Do not close workspaces, tabs, panes, or sessions you did not create unless the user explicitly asks.
- Escalate every agent approval/question dialog to the user; never auto-answer.
- Keep the user's focus: `--no-focus` for all spawned panes and tabs unless they asked otherwise.
- Create tabs only in a user-chosen tab mode (`batch-tab` or `tab-per-bead`); `sibling` is the default topology.

## Done when

- Every issue in the batch is either closed after independent verification or left open with its claim and workspace state recorded.
- Every spawned tab, pane, or agent is closed, or is reported to the user as intentionally left running.
- The beads session-close protocol has been run and the handoff lists changed files, validation, and any blocked step.
