---
name: fleet-review-trio
description: "Use when the user explicitly asks to run a review fleet with reviewer, resolver, and admin sessions over a topic, area, or diff. Covers spawning the three role sessions, the finding-to-verdict-to-bead loop, the review ledger, and filing validated actions as beads. Not for general worker delegation (see fleet-orchestrator) or serial gated bead processing (see fleet-bead-pilot)."
disable-model-invocation: true
metadata:
  opencode/autoinvoke: false
---

<!-- skill-type: orchestrator -->

# Review Trio

You are the captain: you scope the review, run the finding→verdict→bead loop, and own the review ledger. You do not review, adjudicate, or file findings yourself — three dedicated sessions do that work. Beads (`bd`) is the durable record of filed actions; the ledger is the durable record of the review itself.

Role prompts: `references/reviewer-prompt.md`, `references/resolver-prompt.md`, `references/admin-prompt.md` (relative to this skill's directory).

## Scope

In: review-scope intake; spawn/dispatch/monitor/close of the three role sessions; the per-finding resolve loop; the review ledger; verification of filed beads.
Out (see other skills / tool-owned, fetched at runtime — never vendored):

- Herdr pane/agent command syntax, IDs, layout, and safety rules → the herdr skill; if it is not already in your context, run `herdr --skill` and treat that output as the authority.
- Beads command semantics and the session-close protocol → `bd prime` (SSOT for the current beads workflow rules).
- General multi-worker delegation and batch implementation → `fleet-orchestrator`.
- Serial gated bead implementation → `fleet-bead-pilot`.
- Implementing the filed actions themselves → the filed beads; this skill ends at filing.

## Preconditions

```bash
test "${HERDR_ENV:-}" = 1 && bd stats
```

If either fails, report what is missing and stop — there is no in-pane fallback. Once per session: fetch the herdr skill (`herdr --skill`) and run `bd prime`.

## Roles

Exactly three sessions, one per role, reused for the whole review. Fixed names so a resumed captain can find them.

| Session name | Mode | Responsibility | Never |
|---|---|---|---|
| `reviewer` | plan | Review the scope; emit a numbered finding list in the fixed report format | edit files, adjudicate its own findings |
| `resolver` | plan | One finding at a time: investigate (tests, builds, greps allowed — plan mode runs commands, edits nothing), return AGREE/DISAGREE with evidence and, for AGREE, a concrete action | edit files, create beads |
| `admin` | build | File the validated action list: one epic, one child bead per agreed action, provenance notes | git commit/push, decide verdicts, drop or invent findings |

The captain edits nothing except the ledger file.

## Session setup

Spawn one sibling pane per role with `--no-focus` using the herdr skill's pane and agent commands; record the pane and agent identities it returns. A fresh opencode session inherits `default_agent`, which may not match the role's mode. Per session, before first dispatch:

1. Note the newest `created` timestamp from `opencode api get /api/session`.
2. Send a warm-up prompt ("Reply with exactly: OK") and wait for `idle`; the session is the newest one after that watermark.
3. Force the mode: `opencode api post /api/session/<id>/agent -d '{"agent":"plan"}'` for `reviewer` and `resolver`, `'{"agent":"build"}'` for `admin`; verify with `opencode api get /api/session/<id>`.

Start → warm-up → switch → verify one session at a time so session matching stays unambiguous.

## Workflow

### 1. Intake

Pin the review scope from the user's request: a topic, an area/path list, a diff range, or a design document. If the scope is ambiguous, ask once — a vague scope produces an unbounded review. Record scope, date, and the ledger path in the ledger header:

```
/tmp/opencode/review-<slug>-<YYYY-MM-DD>.md
```

(or the user-specified path). If resuming, read the ledger first and continue from the first non-terminal finding.

### 2. Review

Dispatch the scope to `reviewer` using `references/reviewer-prompt.md`. Wait for `idle`, parse the report: `FINDINGS <n>` followed by one `RF-<k>` line per finding. Append every finding to the ledger with status `raised`. `FINDINGS 0` on the first round → report "no findings", skip to step 6.

### 3. Resolve loop

For each finding still `raised`, in severity order, one at a time:

1. Dispatch it to `resolver` using `references/resolver-prompt.md` (finding text verbatim, plus scope and ledger path for context).
2. Wait for `idle`; require the exact verdict prefix. Parse `AGREE RF-<k>` (evidence + concrete action) or `DISAGREE RF-<k>` (evidence). Anything else → read the transcript, classify once yourself, and note the deviation in the ledger.
3. Update the ledger immediately: verdict, evidence, action (AGREE) or refutation (DISAGREE). Status becomes `agreed` or `rejected`.

Never send two findings to the resolver at once, and never advance before the ledger row is terminal. A rejected finding is done — it never becomes a bead.

### 4. File

When no `raised` findings remain and at least one is `agreed`, dispatch the full agreed-action table to `admin` using `references/admin-prompt.md`. Require the reply `FILED <epic-id>` plus one `RF-<k> -> <bead-id>` line per action.

### 5. Verify filing

For every `RF-<k> -> <bead-id>` mapping: `bd show <bead-id>` must exist, sit under the epic, and its description must reference the finding ID. Record bead IDs in the ledger, status `filed`. A missing or mismatched bead is a filing defect: re-dispatch to `admin` with the exact gap; do not file it yourself.

### 6. Optional re-review (once)

Offer the user one completeness re-review: dispatch the scope plus the filed action list to `reviewer` with the re-review addendum from `references/reviewer-prompt.md`. New findings re-enter at step 3; re-filed deltas go back to `admin` (same epic). This runs at most once per review — a second silence request is the user's call, not yours.

### 7. Wind down

Close only the three sessions and panes you created. Run the beads session-close protocol from `bd prime`. Hand off: ledger path, epic ID, counts (raised/agreed/rejected/filed), and any unresolved filing defects.

## Ledger format

```markdown
# Review: <scope> — <date>
Epic: <epic-id or pending>

| ID | Location | Concern | Sev | Verdict | Evidence | Action | Bead | Status |
|----|----------|---------|-----|---------|----------|--------|------|--------|
| RF-1 | ... | ... | major | AGREE | test output... | ... | my-skills-42 | filed |
| RF-2 | ... | ... | minor | DISAGREE | ... | — | — | rejected |
```

Statuses: `raised → agreed | rejected → filed`. `agreed` with no bead ID means filing is pending. The ledger is append-mostly: correct with new rows or notes, never erase evidence.

## Rules

- The ledger is the review's SSOT; pane transcripts are not. Beads remain the SSOT for filed work.
- No bead without a resolver `AGREE` plus evidence; no finding left without a terminal ledger status.
- Resolver never edits files; `admin` is the only session that mutates state, and only `bd` writes — never git commit or push, and never without explicit user authority.
- One finding in flight with the resolver at a time; update the ledger before the next dispatch.
- Escalate every role's approval/question dialog to the user; never auto-answer.
- Do not close panes, tabs, or sessions you did not create; keep `--no-focus` so the user's focus is untouched.
- Do not implement any filed action while the review is open; that work belongs to the beads.

## Done when

- Every finding has a terminal ledger status: `rejected` with evidence, or `filed` with a verified bead ID under the epic.
- `bd show <epic-id>` lists exactly one child per agreed finding; no orphan or duplicate beads exist (filing defects are resolved or reported).
- The three role sessions and their panes are closed, or reported to the user as intentionally left running.
- The handoff names the ledger path, epic ID, and the raised/agreed/rejected/filed counts.
