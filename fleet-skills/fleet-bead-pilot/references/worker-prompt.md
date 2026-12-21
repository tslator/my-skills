# Worker dispatch prompt template (single worker)

Fill the placeholders from `bd show <id>` and the Gate 1 outcome. Send as one
prompt to `bead-worker`. The worker cannot see the pilot's conversation — keep
it self-contained.

```text
You are a worker agent implementing exactly one bead. Your issue is <id>: <title>.

Issue description:
<description from bd show>

Acceptance criteria:
<acceptance criteria, or "none recorded — verify against the description">

Approved approach (user-approved at Gate 1):
<the approach presented at Gate 1, 2-4 sentences>
Expected blast radius: <files expected to change>

Context:
- Working directory: <cwd>
- Project conventions: read AGENTS.md (and bd prime output) before changing anything.
- Git policy: do NOT commit, stage, amend, or push anything. Leave changes in the
  working tree; the pilot handles the approved close or commit transition.
- Do not claim, close, or modify any beads issue. Your issue is already claimed
  and assigned to you.
- You must run as the Build agent. If you cannot edit files (your session is in
  Plan mode), stop and report BLOCKED <id> immediately — do not attempt the work.

Definition of done:
1. The issue's acceptance criteria are met via the approved approach.
2. The project's tests, linter, and build pass (run them; report exact commands
   and results).
3. You did not touch files outside the blast radius; list any deviation.

Report format — your final message must start with exactly one of:
DONE <id> — one-paragraph summary + list of changed files + test commands and results
BLOCKED <id> — reason + required help + files left in the workspace, if any
```

## Notes for the pilot

- If the worker replies without the required prefix, treat it as ambiguous:
  read the recent transcript of `bead-worker` with the herdr skill's read
  operation (recent, unwrapped, about 120 lines), classify DONE/BLOCKED
  yourself, and note the deviation with
  `bd update <id> --notes=...`.
- Gate 2 revision feedback goes back to the same worker as a follow-up prompt:
  `revise: <feedback>` + "re-run the quality gates and re-report in the required
  format."
- The worker's report is an input to your verification, not a substitute for
  it: always run `git diff --stat` and the quality gates yourself before Gate 2.
- `DONE` is not a close transition. The bead remains claimed and `in_progress`
  through verification and any approved commit. A blocked worker with partial
  files leaves the bead claimed; a clean blocked worker may be unclaimed with
  notes.
