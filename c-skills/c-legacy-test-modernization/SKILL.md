---
name: c-legacy-test-modernization
description: "Use when pinning the behavior of legacy C before a refactor or modernization step. Covers characterization tests derived from observed behavior, quirk and side-effect recording, golden outputs, and before-and-after equivalence runs that prove a change preserved behavior. Not for the modernization workflow itself (see c-legacy-c-modernization), general unit test design (see c-unit-testing), test doubles (see c-mocking-and-test-doubles), coverage measurement (see c-code-coverage)."
---

# Legacy Test Modernization

The goal is not to test what the code *should* do — it is to pin what it currently *does*,
quirks included, so each modernization step can be proven behavior-preserving. A step you
cannot prove equivalent is a rewrite, not a refactor.

## Scope
In: characterization tests for legacy code — deriving expectations from observed output,
pinning side effects and globals, golden files, the before/after equivalence protocol, and
stating what a host suite cannot characterize.
Out (see other skills): the modernization steps and their ordering → c-legacy-c-modernization,
framework choice and test layout → c-unit-testing, seams and recording fakes →
c-mocking-and-test-doubles, coverage instrumentation → c-code-coverage, boundary and MC/DC
case derivation → c-safety-test-design.

## Workflow
1. **Derive expectations by running, not reading.** Feed inputs to the legacy code and
   record actual outputs; never hand-write expectations from what the code "should" do —
   the whole point is catching where it disagrees.
2. **Cover the input space the refactor will touch**: boundary points and branch cases (see
   c-safety-test-design for deriving them); the net must catch a behavior change on any
   branch the planned steps touch.
3. **Pin side effects, not just return values**: globals written, call sequences on
   dependencies, output parameters, files written. Silent changes here are the main
   bring-up hazard.
4. **Mark quirks explicitly.** When observed behavior is wrong (a uint16 wrap, a swallowed
   error), pin it anyway and label it "characterized current behavior, not a spec" so
   nobody later mistakes the test for an approval.
5. **Keep the suite host-runnable** with a free framework (Unity, CMocka, GoogleTest);
   hardware- and timing-dependent behavior goes on the cannot-characterize list, never into
   a flaky host test.
6. **Run the equivalence protocol**: suite passes against untouched legacy code → apply
   one modernization step → re-run the suite *unchanged*. A step that forces a test edit is
   a behavior change: revert it or split it out as its own reviewed change.
7. **Verify**: every test predates the change in git history and passes untouched after it.

## What to pin per function
| Aspect | How |
|---|---|
| Return values | assert per case |
| Globals written | snapshot before/after; assert the delta |
| Calls made | recording stubs: sequence plus counts (see c-mocking-and-test-doubles) |
| Output parameters | assert after the call |
| Files and serialized records | golden files (section below) |
| Timing and hardware behavior | list as uncharacterized; do not fake it |

## Golden outputs
For large or structured outputs (serialized records, tables, reports):
- Store the expected bytes or text in a golden file next to the test; compare exactly;
  print a diff on mismatch.
- Regenerate goldens only in a dedicated `golden:` commit, reviewed as a behavior change —
  a silently regenerated golden is a deleted test.

## Rules
- Never write expectations from intent; write them from observed output.
- Never fix a quirk in the same step as the refactor; the pin documents it, the fix is a
  separate behavior change with its own review.
- Never edit a characterization test to make a refactor pass; that is the equivalence
  proof failing, not the test being wrong.
- Never fake hardware or timing in the host suite; record it as uncharacterized instead.
- Never leave the suite dependent on the machine it was recorded on (absolute paths,
  wall-clock reads, unreproducible seeds).

## Done when
- The suite passes against the untouched legacy code and every test predates the change in
  git history.
- Every branch the planned steps touch has at least one pinning case.
- Every quirk found is pinned and labeled as current behavior, not a spec.
- The cannot-characterize list is written and reviewed (hardware, timing, inputs that
  cannot be reproduced).
- Each modernization step re-ran the suite unchanged and green before it shipped.
