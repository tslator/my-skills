---
name: c-code-review
description: Use when reviewing a C diff for defects. Covers ownership and lifetime review, bounds and index checks, error-path and cleanup completeness, concurrency assumptions, API and ABI break detection, test adequacy, comment and commit-message expectations. Not for automated analyzer configuration (see c-static-analysis), formal rule programs and waivers (see c-coding-standards), style-only questions (see c-formatting-and-linting), per-rule MISRA C audits (see c-code-review-misra).
---

# Code Review

## Scope
In: reading a C diff to find defects the compiler and the tests will not — lifetime, bounds,
cleanup, concurrency, interface breakage, and whether the tests actually prove anything.
Out (see other skills): analyzer setup and triage → c-static-analysis, mandated rule sets
and waivers → c-coding-standards, formatting and whitespace → c-formatting-and-linting,
interface design policy → c-api-design, release-time ABI reports →
c-release-and-versioning.

## Workflow
1. **Read the commit message before the code.** If it does not say what changed and why, or
   the diff contains an unrelated reformat, ask for it to be split before reviewing.
2. **Establish the contract first**: what does this function promise about ownership, error
   reporting, and thread safety? Most C defects are the code disagreeing with its own header
   comment.
3. **Review the error paths before the happy path.** The success path is usually copied from
   a working example; the failure path is new and untested.
4. **Trace every allocation and every borrowed pointer** from creation to release, including
   the early `return` you are about to approve.
5. **Check the tests by mutating them mentally**: name one line of production code the new
   test would catch if it were deleted. If you cannot, say so.
6. **Write findings as questions with a concrete failure scenario** ("if `parse` returns
   `-ENOMEM` here, `buf` leaks — is that reachable?"), not as verdicts.

## Ownership and lifetime review
- For every pointer parameter, decide and confirm: does the callee take ownership, borrow for
  the duration of the call, or return a pointer into caller-owned memory? The header must say
  which, and the diff must match. See c-pointers-and-memory for the vocabulary.
- The classic review catches: returning a pointer to a stack local or to a `static` buffer
  (breaks reentrancy), `free`ing a caller's pointer, storing a borrowed pointer past the call
  that supplied it, and `realloc` results assigned over the original pointer (leak on failure).
- Check that every `strdup`/`asprintf`/`malloc` has exactly one owner and one free site, and
  that a function which takes ownership says so in its name or documentation.
- Flag any function that returns a pointer the caller must free with a *different* allocator
  (`malloc` here, `pool_free` there).

## Bounds, indices, and arithmetic
- Every index derived from input must be checked against the element count *before* use;
  `for (i = 0; i <= n; i++)` and `arr[len]` are the two shapes to grep for.
- Check the size argument of every `memcpy`/`snprintf`/`read` is the destination capacity, not
  the source length, and that `sizeof p` was not used where `sizeof *p` was meant.
- Signed/unsigned mixing in a loop bound (`i < some_unsigned - 1`) is an underflow waiting to
  happen; see c-types-and-data-representation and c-strings-and-buffers.
- Allocation size expressions: `malloc(n * sizeof *v)` overflows silently for large `n`.

## Error paths and cleanup completeness
- In a `goto`-ladder function, verify each label matches one resource and each `fail_*` label
  is reached by exactly the paths that hold that resource — a ladder with a missing rung is the
  most common C leak. See c-error-handling for the pattern.
- Check every call that can fail is checked, including the ones people skip: `fclose`,
  `fflush` on close, `write` partial writes, `pthread_create`, `realloc`.
- Confirm the function's error convention is consistent (negative errno vs `-1` with `errno`
  vs out-parameter) and that the caller uses the same convention.
- Look for cleanup that is unreachable because the error was returned first, and for
  `assert` used where a runtime check is required.

## Concurrency assumptions
- Ask what protects each file-scope or heap field touched in the diff, and where the lock is
  taken. "It is only called from one thread" must be written down, not assumed.
- Flag: lock acquired after the data was already read, check-then-act across the unlock,
  nested lock order differing from elsewhere in the tree, and `volatile` used as a
  synchronisation primitive (it is not — see c-concurrency-and-atomics).
- Flag callbacks that may be invoked while a lock is held, and any signal handler that now
  calls something not async-signal-safe.

## Interface and ABI break detection
- Public header changes are the review surface that matters. Check: struct field added or
  reordered, function signature or return type changed, enum member inserted in the middle,
  a macro's value changed, a `static inline` added to a header without `static`.
- Any of those is an ABI break for installed libraries: it needs a soname decision (see
  c-release-and-versioning) and an explicit note in the commit message.
- Check exported symbol visibility did not widen by accident, and that a new public function
  has a documented ownership and error contract before it ships.

## Test adequacy
- New branch means new test; ask for the test in the same commit, not a follow-up.
- Reject tests that assert only "did not crash", assert on log wording, or assert on a value
  the code cannot get wrong. Boundary inputs (0, 1, max, max+1) are required for anything with
  a length (see c-unit-testing).
- A fix for a memory bug must come with a sanitizer-clean run, and a fix for a parser bug with
  the crash input kept as a regression case (see c-sanitizers-and-runtime-checks,
  c-fuzz-testing).

## Rules
- Never approve a diff that mixes a reformat with behaviour changes.
- Never approve a public header change without an explicit ABI decision.
- Never approve an unchecked return value from an allocator or a `realloc` assigned in place.
- Never ask for a style preference to be changed; that belongs to the formatter (see
  c-formatting-and-linting), not to the review.
- Never accept "the analyzer is clean" as evidence of correctness — it covers a subset (see
  c-static-analysis).
- Never let a defect fix merge without the regression test that would have caught it.

## Done when
- Every allocation and borrowed pointer in the diff has a named owner and one free site.
- Each error path releases exactly what it acquired, and each failing call is checked.
- Any public header change carries an explicit ABI decision and a soname note.
- Each new branch has a test that fails without the change, and a sanitizer run is clean.
- The commit message states the defect and the fix, not just the file touched.
