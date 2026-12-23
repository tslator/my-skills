---
name: c-comment-cleanup
description: Use when reviewing existing C comments without editing source files. Covers comment completeness, readability, accuracy, proposed revisions, and maintainer questions. Not for writing or revising comments (see c-comment-authoring).
---

# C Comment Cleanup

## Scope
In: review C comments for completeness, readability, and support in the
available code and source material; report findings and suggested revisions.
Out (see other skills): write or edit comments → c-comment-authoring;
broader C documentation systems and guides → c-documentation.

## Workflow
1. **Confirm the review target**: use the specified files or directories.
   Read relevant declarations, definitions, callers, and project conventions
   so findings are grounded in context.
2. **Check file-level blocks**: inspect each `.h` and `.c` file for a block
   and verify that it describes the interface or implementation, respectively.
3. **Check function blocks**: include static functions and compare declarations
   with definitions. Verify purpose, every parameter and known constraint,
   return values and error conditions, plus applicable operational notes.
4. **Check readability and accuracy**: look for task-context references,
   compressed fragments, code narration, cluttered citations, unsupported
   claims, and duplicated interface details.
5. **Report actionable findings**: include location, existing comment or
   absence, problem, and a proposed revision. Preserve technical meaning and
   required markers.
6. **Separate unknowns**: list facts that cannot be established under
   `Needs maintainer input`, phrased as questions. Finish with the summary
   table specified below.

## Review criteria
- **File-level block**: every `.h` and `.c` file has one. A header block
  describes purpose and caller-facing contract; a source block describes
  implementation. Report missing or wrongly oriented blocks.
- **Function blocks**: every function has a purpose, all parameter meanings
  and known constraints, return values and error conditions, and applicable
  notes about re-entrancy, thread safety, locking, blocking, interrupt
  context, ownership, side effects, expected errors, and preconditions.
- **Header/source split**: the header holds the full contract for a declared
  function; its source definition focuses on implementation and adds only
  constraints not already in the header. Static functions need their
  applicable full block in the source.
- **Readability**: comments use natural prose, explain information not
  apparent from code, and do not rely on Beads or task context. Multiple
  references belong in a list or table after the prose, not scattered inline.
- **Accuracy**: check claims against the code and available material,
  especially concurrency, re-entrancy, and error behavior. Do not infer a
  guarantee from silence.

## Findings
For each finding, provide:
- File and location, using line numbers when available.
- The existing comment, or a clear note that a comment is missing.
- The specific completeness, readability, or accuracy problem.
- A proposed revision that preserves conditions, qualifications, traceability
  references, and tool-recognized markers.

Do not recommend deleting a comment solely because it is long. Keep useful
detail and improve clarity without changing technical meaning. Do not edit
files during this review.

## Summary table
End with a table containing one row per reviewed file and these columns:
`File`, `Missing file block`, `Functions missing blocks`,
`Comments needing rewrite`, and `Open questions`.

## Rules
- Keep findings specific and evidence-based; do not report unsupported claims
  as facts.
- Do not invent intent, rationale, thread-safety, re-entrancy, or error
  behavior. Put unresolved points under `Needs maintainer input`.
- Never modify source files as part of this review.
- Preserve required technical meaning and project-recognized comment markers
  in every proposed revision.

## Done when
- Every target file and function has been checked against the criteria.
- Each finding has the required evidence and proposed revision.
- Unresolvable questions are listed separately for maintainers.
- The per-file summary table is present, and no files were edited.
