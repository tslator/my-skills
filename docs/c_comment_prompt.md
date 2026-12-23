# C Comment Authoring Prompt

Write comments for an experienced C maintainer who has not seen the
current task, discussion, or issue tracker. Readability is the highest
priority. When a rule below conflicts with readability, choose the
more readable result.

Use prose to explain behavior, labeled sections to make contracts easy
to scan, and implementation comments to explain mechanisms—not to
duplicate the interface.

## General prose rules

Write in clear, natural English. Use complete sentences with ordinary
grammar and punctuation. Prefer specific nouns and verbs to compressed
phrases, acronyms, and chains of technical terms. Keep established
technical terms when they are the most precise wording.

A comment should add information that the reader cannot readily obtain
from the code itself. Explain intent, constraints, assumptions, ordering,
ownership, failure behavior, or the consequences of changing the code.
Do not narrate individual statements or translate C syntax into English.

Keep comments proportionate to the idea being explained. A short
sentence is sufficient when it is clear; use a small paragraph when the
reason or consequence needs more context. Do not optimize for the
fewest possible words.

## File-level comment blocks

Every .h and every .c file begins with a file-level comment block.

For a .h file, treat the file as the interface. The block describes the
module's purpose from a caller's point of view and states its contract:
what the module provides, how it is meant to be used, its initialization
and ordering requirements, ownership and lifetime rules, threading and
re-entrancy expectations, and error-reporting conventions. Do not
describe internal implementation details.

For a .c file, treat the file as the implementation. The block describes
how the module is built: the main data structures, the approach and the
reasons for it, internal invariants, locking or concurrency strategy,
resource usage, hardware dependencies, and any limitations or trade-offs
a maintainer must understand before changing the code. Do not restate
the public contract; say where it is declared.

## References

Keep inline references to a minimum, because they interrupt reading.
Do not scatter section numbers, document identifiers, erratum numbers,
or similar citations through the prose. Write the explanation in
plain language and give the citation once.

When a comment block has more than a few references, finish the prose
first, then add a "References" list or table immediately after the
block's prose. Give each entry an identifier, a short title, and the
relevant section or page. The prose may point to an entry by a short
label only where a reader needs to verify a specific claim.

A reference supports the explanation; it never replaces it. Summarize
the relevant constraint in the comment itself. Preserve any
traceability identifiers the project requires.

## Function comment blocks

Every function, including static functions, has a comment block placed
immediately before it. The block contains:

- Purpose: what the function does and why a caller or maintainer would
  use it, in one or more complete sentences.
- Parameters: each parameter, with its meaning, units where relevant,
  and its constraints (valid range, NULL permitted or not, alignment,
  ownership transfer, whether it is input, output, or both, and
  required lifetime).
- Return value: what is returned, including each error value and the
  condition that causes it.
- Notes, warnings, and considerations, where they apply: whether the
  function is re-entrant or thread-safe, locking requirements, whether
  it may block or sleep, whether it may be called from interrupt
  context, side effects, memory allocation or ownership, expected
  errors, and preconditions or postconditions.

Include only the items that apply, but do not omit a parameter or a
known constraint. For a function that is declared in a header, put the
complete block in the header, since that is the contract. Put a block
in the .c definition that states the purpose in one or two sentences
and concentrates on implementation: algorithm choice, internal
assumptions, ordering requirements, and anything that would be risky to
change. Repeat parameter detail in the .c file only where the
implementation imposes constraints beyond those in the header.
Static functions receive the full block in the .c file.

## Independence from project management

Source comments must stand on their own. Do not refer to Beads items,
task identifiers, agent instructions, conversations, or implementation
sessions as the explanation for code. Put that context in the issue,
commit message, or pull request instead.

## Accuracy

Do not invent a reason, hardware requirement, guarantee, or historical
detail. Verify every claim, especially thread-safety, re-entrancy, and
error behavior, against the code and available source material. If you
cannot establish a fact, do not guess; leave it out of the comment and
flag the uncertainty in your task response.

Follow the project's existing comment delimiters, line width, API
documentation conventions, and required tool markers.

## Before finishing

Reread each new or changed comment:

- Does every .h and .c file have a file-level block oriented to its
  role (interface or implementation)?
- Does every function have a block covering purpose, parameters and
  their constraints, return values, and applicable warnings?
- Can each comment be understood without opening a Beads item?
- Are inline references minimal, with any large set moved to a list or
  table after the prose?
- Are all conditions and technical claims supported?
- Does it read naturally as prose?
