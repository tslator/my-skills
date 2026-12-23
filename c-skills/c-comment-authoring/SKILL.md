---
name: c-comment-authoring
description: Use when writing or revising comments in C headers and source files. Covers file and function comment blocks, interface contracts, implementation notes, references, and accuracy checks. Not for reviewing existing comments without editing (see c-comment-cleanup).
---

# C Comment Authoring

## Scope
In: write and revise comments in C `.h` and `.c` files, including file-level
blocks, function contracts, implementation notes, and references.
Out (see other skills): review existing comments without editing →
c-comment-cleanup; Doxygen configuration, man pages, and project guides →
c-documentation.

## Workflow
1. **Inspect the target and its contract**: read the code, declarations,
   callers, tests, and existing comment conventions before writing. Verify
   behavioral claims against available evidence.
2. **Write the file-level block**: give every `.h` and `.c` file a block
   suited to its interface or implementation role.
3. **Document every function**: include public, private, and static
   functions, following the header/source split below.
4. **Add references only when useful**: explain the constraint in prose,
   then list multiple references after the prose.
5. **Review and verify**: read comments in context, check technical claims,
   and preserve the project's delimiters, width, conventions, and markers.

## File-level blocks
- A `.h` block describes the module to callers: purpose, intended use,
  initialization and ordering, ownership and lifetime, threading and
  re-entrancy, and error reporting where applicable.
- A `.c` block describes the implementation: main data structures, approach
  and rationale, internal invariants, concurrency strategy, resource use,
  hardware dependencies, and limitations or trade-offs that matter to
  maintainers.
- Do not put implementation details in the header block or repeat the public
  contract in the source block. The source block may point to the header where
  the contract is declared.

## Function blocks
- Put a block immediately before each function, including static functions.
- State the purpose in complete sentences. Explain why the function exists,
  not what each C statement does.
- For every parameter, state its meaning and applicable constraints:
  units, valid range, nullability, alignment, ownership, direction, and
  required lifetime.
- Explain the return value and each error value, including the condition that
  produces it.
- Include applicable notes about re-entrancy, thread safety, locking,
  blocking or sleeping, interrupt-context use, side effects, allocation,
  ownership, expected errors, and preconditions or postconditions.
- Put the full contract for a header-declared function in the header. Its
  `.c` definition gets a concise purpose and implementation-focused notes;
  repeat parameter details only for constraints the implementation adds.
- Static functions have the full applicable contract in the `.c` file.

## Readable and accurate prose
- Write clear, natural English with complete sentences and ordinary
  punctuation. Prefer specific nouns and verbs while retaining precise
  technical terms.
- Explain intent, constraints, assumptions, ordering, ownership, failure
  behavior, or consequences of change that a reader cannot infer readily
  from the code. Do not narrate statements or translate syntax.
- Keep each explanation proportionate to the idea. Do not remove useful
  detail merely to minimize length.
- Never invent rationale, hardware requirements, guarantees, or history.
  Verify claims about concurrency, re-entrancy, and errors against code and
  available source material. Flag unresolved uncertainty in the task response.
- Write comments that stand alone. Never cite Beads items, task IDs,
  conversations, agent instructions, or implementation sessions as rationale.

## References
- Keep inline citations minimal so they do not interrupt the explanation.
- When a block has more than a few references, finish the prose first and add
  a `References` list or table immediately after it.
- Give each entry an identifier, short title, and relevant section or page.
  Use a short label in prose only when a specific claim needs a reference.
- A citation supports an explanation; it never replaces it. Summarize the
  relevant constraint in the comment and preserve required traceability IDs.

## Rules
- Follow project comment delimiters, line width, API documentation conventions,
  and tool-recognized markers.
- Do not duplicate the interface in implementation comments.
- Do not omit a known parameter constraint or error condition.
- Keep issue-management and task context out of source comments.

## Done when
- Every target `.h` and `.c` file has an appropriately oriented file block.
- Every target function has a complete block in the correct location.
- Every claim is supported, references are readable, and uncertainty is
  reported rather than guessed.
- Comments read naturally in context and follow project conventions.
