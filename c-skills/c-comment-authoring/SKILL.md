---
name: c-comment-authoring
description: Use when writing or revising comments in C headers and source files. Covers the reader model, what earns a comment, deletion criteria, interface contracts, references, and accuracy checks. Not for reviewing existing comments without editing (see c-comment-cleanup).
---

# C Comment Authoring

## Scope
In: write and revise comments in C `.h` and `.c` files.
Out (see other skills): review existing comments without editing → c-comment-cleanup;
Doxygen configuration, man pages, and project guides → c-documentation.

## Reader model and the test for every comment

The reader is standing in the code, does not have the specification open, and may
be about to change it. A comment earns its place only if it carries information
the reader cannot recover from the code, the header, or one ordinary lookup.
Apply the deletion test: **if this comment were deleted, would a competent
reader lose information or make a mistake?** If neither, deleting it is the
correct outcome, not a gap. Before writing, name the reader's question; if you
cannot name one, do not write the comment.

## What earns a comment

- **Rationale** the code cannot express: why this approach, why not the obvious
  one, what breaks if it is reordered.
- **Consequence of change**: why two sites must match, what silently stops
  working.
- **Non-obvious invariant**: a fact a future edit can violate without a compiler
  or test catching it (a divisor that must stay positive, a counter that must
  persist across a reset).
- **Contract**: what a caller must guarantee and may rely on — nullability,
  units, range, alignment, ownership and lifetime, direction, thread and
  interrupt safety, blocking, and each error condition with what produces it.
- **Trap**: a subtlety that reads as wrong or does nothing (a NaN that fails
  every comparison, a two's-complement wrap cast).
- **Silent behavior**: anything the code declines to report, and why that is safe.

## What does not

- Narration of statements or translation of syntax.
- **Spec transcription.** If a specification defines the rule, summarize in one
  line the constraint that matters *here* and cite the section. The copy drifts;
  the spec is the owner.
- **Duplication.** The header owns the caller contract. The source owns
  implementation notes. Neither repeats the other, and neither repeats the spec.
- Task history: beads, ticket IDs, agent sessions, review rounds, dates.
- Restating a Design-by-Contract predicate. Where a precondition macro encodes
  the check, the prose says *why it matters*, never the predicate again.

## Length budget

- File-level block: about 10 lines. Function block: about 5 lines.
- Exceeding either requires a stated reason — a genuinely non-obvious invariant,
  or a contract with many constraints. If you cannot state the reason, cut. A
  long block mixing unrelated facts is usually two comments or zero.

## Placement

- Put a comment where the reader will hit it: a member comment goes immediately
  above the member it describes; an ordering constraint belongs at the call site
  that can violate it, not only in the callee.
- The full contract for a header-declared function lives in the header. Its
  definition in the source gets a purpose line plus implementation notes, and
  repeats a parameter constraint only if the implementation adds one. Static
  functions carry their full contract in the source.
- File blocks: a header block addresses callers (purpose, use, initialization and
  ordering, ownership, threading, error reporting); a source block addresses
  maintainers (approach and rationale, internal invariants, resource and hardware
  dependencies, limits). Never swap the two or repeat the public contract in the
  source block.

## References

- A citation supports an explanation; it never replaces one. The prose must stand
  alone if the cited document is renumbered.
- Name the document. When several specs share one `§N` numbering space, `§4`
  alone is unresolvable: write `protocol §6`, `safety §4`, `storage §10`. A
  bare `§N` is a defect.
- Prefer a marker line for a module's governing spec, after the file block:
  `/* design: <spec-name> §6 */`. Keep inline citations to the one or two claims
  that need them, at the end of the prose.
- Never cite a bead, ticket, conversation, or agent session. Traceability lives
  in commit messages and the tracker; `git blame` connects code to commit.

## Accuracy

- Verify claims about concurrency, re-entrancy, blocking, and error behavior
  against the code. Never infer a guarantee from silence, invent rationale or
  hardware requirements, or guess: report unresolved uncertainty.
- Prose must be readable English: complete sentences, ordinary punctuation,
  specific nouns and verbs. A sentence needing three cross-document lookups to
  decode is not precise, it is compressed.

## Workflow

1. Read the code, its declaration, its callers, its tests, and the project's
   existing conventions. Note where the contract already lives.
2. List the questions a reader would bring to this file or function.
3. Write only the answers to those questions, in the locations above.
4. **Post-pass.** Re-read in context, checking for comments orphaned by a
   previous edit, contracts duplicated across spec/header/source, bare `§`
   references, task IDs, and blocks over budget without a stated reason.
5. Report the net line change and any uncertainty.

## Rules

- Follow the project's comment delimiters, line width, and tool-recognized markers.
- Do not omit a known parameter constraint or error condition.
- Do not delete a comment you have not verified is uninformative; some long
  comments carry real invariants. Judge by content, not length alone.

## Done when

- Every comment passes the deletion test, or you can state the question it answers.
- No spec text is transcribed; every spec dependency is a qualified citation
  plus a local summary.
- No bare `§` reference and no task ID remains in the touched files.
- Header and source do not duplicate each other.
- The comment layer is no longer than the ideas it carries.
