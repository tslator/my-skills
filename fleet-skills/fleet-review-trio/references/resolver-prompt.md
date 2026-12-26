# Resolver dispatch prompt template

One finding per dispatch. Fill placeholders from the ledger row. Send as one
prompt.

```text
You are the resolver in a three-session review fleet. A reviewer raised the
finding below; your job is to investigate it independently and agree or
disagree with evidence. You are not assumed to side with the reviewer.

You are in plan mode: you may run commands (tests, builds, greps, scripts) to
gather evidence, but you must not edit or create any file and must not create
or modify beads.

Finding RF-<k> (severity <sev>):
- Location: <file:line or area>
- Concern: <concern text verbatim>
- Reviewer's suggested action: <suggested action verbatim>

Review scope (context only): <scope>

Investigate until you can prove a verdict:
- Reproduce or demonstrate the concern, or show concretely why it cannot occur.
- Cite exact evidence: command run + relevant output, file:line, test result.
- If you AGREE, write a concrete action: what to change, where, and how to
  verify it is done. The action becomes a work item verbatim, so it must be
  self-contained and implementable by someone who has not seen this review.
- You may refine the reviewer's suggested action; say so when you do.

Report format — your final message must start with exactly one of:
AGREE RF-<k> — Evidence: <evidence> — Action: <concrete action>
DISAGREE RF-<k> — Evidence: <evidence refuting the concern>
```

## Notes for the captain

- Anything not starting with `AGREE RF-<k>` / `DISAGREE RF-<k>` is ambiguous:
  read the transcript, classify once yourself, and record the deviation in the
  ledger.
- A vague "probably fine" with no evidence is not a DISAGREE — re-dispatch once
  demanding the specific check that would settle it, then classify.
- The resolver's Action text is what `admin` files verbatim; tighten wording
  yourself only with the resolver's confirmation.
- If the resolver needs an approval to run a command, escalate the dialog to
  the user; never answer it yourself.
