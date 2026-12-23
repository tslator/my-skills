# C Comment Cleanup Review Prompt

Review the comments in [specified files or directories] for readability
and completeness. Do not edit any files during this review.

Use prose to explain behavior, labeled sections to make contracts easy
to scan, and implementation comments to explain mechanisms—not to
duplicate the interface.

Check each file against these criteria:

1. **File-level block.** Each .h and .c file has one. A .h block describes
   the interface and contract. A .c block describes the implementation.
   Report a file that is missing a block, or whose block is oriented to
   the wrong role (for example, a .h block that describes internals).

2. **Function blocks.** Each function, including static functions, has a
   block that states its purpose, describes each parameter and its
   constraints, explains the return value and error conditions, and
   notes applicable considerations such as re-entrancy, thread safety,
   blocking, interrupt-context use, ownership, and expected errors.
   Report missing blocks, missing parameters, and unstated constraints.
   For functions declared in a header, expect the full contract in the
   header and an implementation-oriented block in the .c file.

3. **Readability.** Report comments that rely on Beads or task context,
   use compressed technical fragments, restate the code, or are
   cluttered with inline references. Where a block has many references,
   propose moving them to a list or table after the prose.

4. **Accuracy.** Report claims that cannot be verified from the code or the
   available material, especially about thread safety, re-entrancy, and
   error behavior.

For each finding, show the file and location, the existing comment (or
note that it is missing), the problem, and a proposed revision.
Preserve technical meaning, conditions, qualifications, required
traceability references, and tool-recognized markers. Do not propose
removing a comment merely because it is long.

If the intent, reason, or a behavior such as thread safety cannot be
determined, list it under "Needs maintainer input" with the question to
answer. Do not invent an explanation or a guarantee.

Finish with a summary table: file, missing file block, functions
missing blocks, comments needing rewrite, open questions.
