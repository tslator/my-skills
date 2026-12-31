---
name: c-comment-cleanup
description: Use when reviewing existing C comments without editing source files. Covers finding the comments that mislead, spec transcription, duplication, ambiguous references, and proposed revisions or deletions. Not for writing or revising comments (see c-comment-authoring).
---

# C Comment Cleanup

## Scope

In: review C comments for whether they inform a reader, and report findings and
proposed revisions. Out (see other skills): write or edit comments →
c-comment-authoring; documentation systems and guides → c-documentation.

## Workflow

1. **Confirm the target**: use the specified files or directories; read the
   relevant declarations, definitions, callers, and project conventions so
   findings are grounded in context.
2. **Judge each comment against the reader**: the reader is in the code, does
   not have the specification open, and may be about to change it. Apply the
   deletion test from c-comment-authoring: if the comment were deleted, would
   a competent reader lose information or make a mistake? Report comments that
   fail it as deletions, not as rewrites.
3. **Sweep every reviewed file for the defects listed under Review criteria.**
4. **Report** the ranked findings, delete-outright list, and net line delta
   specified under Findings. Never edit files during the review.

## Review criteria

A file can be fully "documented" and still be unreadable; judge against the
reader, not a checklist of required fields. Check specifically for:

- **Spec transcription.** A comment reproducing rules that a specification
  already owns. The correct form is a one-line local summary plus a qualified
  citation. These are the most common and most costly defect: they inflate the
  comment layer and drift from the spec.
- **Duplication.** The same contract in spec, header, and source. The header owns
  the caller contract; the source owns implementation notes.
- **Ambiguous references.** A bare `§N` where the document is not named. Several
  specs share one numbering space, so `§4` alone can point at three different
  sections in one file. Following the wrong one produces a confident wrong
  answer, which is worse than no reference.
- **Task context.** Bead IDs, ticket IDs, session or review references. These are
  unresolvable to a reader without tracker access and go stale; `git blame`
  already carries the link.
- **Orphans.** A comment left by an edit describing something that moved or was
  deleted — typically a member comment sitting above a different member. These
  actively destroy reader trust in the whole comment layer.
- **Wrong scope.** A comment on function A describing the behavior of modules B
  and C, especially when the same summary is repeated inline below it.
- **Compression.** Prose that needs several cross-document lookups to decode
  ("the fault is the OR of STATUS.nvm_error and the storage error set …
  (§5.2, err 6)"). Precision is not compression.
- **Citation-as-substitute.** A comment whose entire content is a section
  reference with no prose.
- **Missing contract.** For functions that have one: absent nullability, units,
  range, ownership, lifetime, thread/interrupt safety, blocking behavior, or an
  undocumented error path.
- **Accuracy.** Verify claims about concurrency, re-entrancy, blocking, and error
  behavior against the code. Do not infer a guarantee from silence.

## Findings

Report a **ranked list**, worst first — the comments that most mislead a reader
or most inflate the layer. For each:

- File and line.
- The existing comment, or a clear note that one is missing.
- The defect, by the category above.
- The proposed revision, or **DELETE** with a one-line reason.

Then a required **Delete outright** section listing comments to remove with no
replacement.

Then **Needs maintainer input** for facts that cannot be established from the
code and available material, phrased as questions.

Close with the net effect: comment lines proposed for removal versus addition,
per file. A review that proposes only additions has not applied the deletion test.

## Rules

- Do not recommend keeping a comment solely because it is long, and do not
  recommend rewriting a comment that should simply be deleted.
- Preserve technical meaning, required markers, and any genuinely load-bearing
  invariant in every proposed revision.
- Keep findings specific and evidence-based. Do not report an unsupported claim as
  fact; put it under `Needs maintainer input`.
- Never modify source files during this review.

## Done when

- Every reviewed file has findings ranked by reader impact.
- A delete-outright list is present (or explicitly empty with justification).
- The net line delta is reported.
- Unresolvable questions are separated for maintainers.
- No files were edited.
