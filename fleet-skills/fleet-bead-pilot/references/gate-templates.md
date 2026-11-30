# Gate prompt templates

Exact wording for the four gates. Every gate is an explicit `question` tool call.
`<id>` = bead ID, `<title>` = issue title. Response handling is identical across
gates unless a gate says otherwise:

- **affirmative** (`approved` / `yes` / `go`) → advance to the next step
- **edits or questions** → answer or adjust within the current step, then re-gate
- **`stop` / `abort`** → close the worker, leave the bead open, report its claim
  and workspace state, and exit the loop. Retain the claim when partial files or
  a commit state need handoff; unclaim only a clean workspace.

## Gate 1 — explain-and-approve

Ask after presenting title, description, acceptance criteria, proposed approach,
blast radius, and offering a bead-description amendment.

> **Gate 1 — approve the approach for `<id>`?**
> Bead: `<id>` — `<title>`
> Approach: <proposed approach in 2–4 sentences>
> Blast radius: <expected files>
> Only an explicit approval starts implementation.

Options: `approved` · `amend bead description first` · `revise approach` · `reject pick (unclaim, next bead)` · `stop`

Gate-specific handling:
- `amend bead description first` → apply the user's text with
  `bd update <id> --description=...`, re-present, re-gate.
- `reject pick` → `bd unclaim <id>`, return to `bd ready`.

## Gate 2 — implement-review

Ask after the worker reports `DONE` and the pilot has independently verified.
Evidence is the pilot's own verification of the worker's output — never the
worker's claims alone.

> **Gate 2 — review the implementation for `<id>`?**
> Changed: <diff --stat summary>
> Tests: <pass/fail counts, exact commands run>
> Deviations: <none | list>

Options: `approved` · `revise (give feedback)` · `stop`

Gate-specific handling: rejection feedback → revise, re-run quality gates,
re-present Gate 2.

## Gate 3 — summary-approve

Ask after writing the one-paragraph summary.

> **Gate 3 — approve `<id>` for completion?**
> Summary: <what changed, why, test evidence, deviations>
> Git mode: <conservative — close with changes uncommitted | commit-enabled>
> Commit plan (commit-enabled only): `<type>: <message> (<id>)`, staged files: <list>

Options: `approved` · `revise` · `stop`

Gate-specific handling: approval authorizes the selected final transition. In
commit-enabled mode, commit first; a failed commit leaves the bead claimed and
open, and the workspace/worker remains available for repair. Close only after
successful verification and commit, exactly once. Conservative mode closes
without a commit. Rejection → return to implementation, then re-gate 2 and 3.

## Loop-continue

Ask before starting the next bead when the user has not pre-authorized a full
backlog run.

> **Continue with the next bead?**
> Closed so far: <list>
> Next ready: `<next-id>` — `<next-title>`

Options: `approved (continue)` · `pick a different bead` · `stop here`

Gate-specific handling: `pick a different bead` → show `bd ready` and let the
user choose. `stop here` → exit the loop cleanly (no bead left half-processed).

## Worker-dialog escalation (not a gate)

Use whenever the `bead-worker` agent shows an approval or question dialog
(detected with the herdr skill's wait-for-blocked operation on `bead-worker`). The pilot must
never answer it itself — surface it verbatim and let the user decide.

> **The worker needs a decision.**
> Agent: `bead-worker` (pane `<pane-id>`)
> Dialog: <exact dialog text>
> Options offered: <exact options>
> Current bead: `<id>` — `<title>`

Options: `approve <option>` · `deny` · `type a custom answer` · `stop`

Gate-specific handling: relay the user's choice to the worker using the herdr
skill's send-prompt operation; `stop` → close the worker and
apply the normal stop/abort handling for the current bead.
