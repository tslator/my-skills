---
name: c-safety-test-design
description: "Use when designing test cases for safety-critical or safety-relevant C. Covers MC/DC test generation with decision and condition analysis, boundary value analysis for fixed-width and scaled types, arithmetic risk analysis, coverage matrices, and stubbing hardware or RTOS calls. Not for framework choice and test layout (see c-unit-testing), test doubles (see c-mocking-and-test-doubles), coverage measurement and gates (see c-code-coverage), safety-process evidence (see c-functional-safety), firmware-on-hardware rigs (see c-embedded-testing)."
---

# Safety Test Design

MC/DC is what ISO 26262 asks for at ASIL C/D (and DO-178C at DAL A); this skill produces
the test cases and the matrix that proves the claim. Measuring coverage afterwards is
c-code-coverage's job — a green coverage bar alone never proves MC/DC.

## Scope
In: test-case design for a C function under test (FUT) — decision/condition decomposition,
MC/DC pairs, boundary value analysis (BVA), arithmetic risk analysis, a coverage matrix,
and the minimal stubs that make the FUT host-runnable.
Out (see other skills): framework choice and build wiring → c-unit-testing, seams and
fakes → c-mocking-and-test-doubles, instrumentation and thresholds → c-code-coverage,
which structural coverage a level requires → c-functional-safety, on-target execution →
c-embedded-testing.

## Workflow
1. **Analyze the FUT**: enumerate every decision (`if`/`else`, `switch`, loop condition,
   ternary) and the conditions inside each; list every numeric parameter with its C type
   and its valid range if narrower than the type range.
2. **Derive MC/DC pairs**: for each condition C of decision D, two cases where C alone
   flips D's outcome while every other condition is held constant. A decision with n
   independent conditions needs at least n+1 cases, not 2^n.
3. **Derive BVA points per parameter** (table below); apply them at the valid range and
   again at the type range when the valid range is narrower.
4. **Hunt arithmetic risks** (table below): for each risky operation record the triggering
   input and the expected safe behavior (clamp, saturate, error return).
5. **Stub external calls** (RTE/BSW APIs, HAL, RTOS) so the suite runs on the host; stubs
   record call counts and last arguments, and tests assert on them.
6. **Emit the coverage matrix** mapping each decision/condition to the cases covering TRUE
   and FALSE; state explicitly which decisions cannot reach MC/DC without refactoring.
7. **Self-check**: re-verify each claimed pair really flips the outcome with the others
   held constant, and each boundary value against the actual type width; state assumptions
   (types, ranges, framework) and what could not be verified without a run.

## MC/DC rules
- A pair differs in exactly the condition under test; all other conditions are held
  constant and the decision outcome must change.
- Short-circuit evaluation hides conditions: in `if (a && f())` with `a` false, `f()`
  never runs; the test design must account for what is actually evaluated.
- A condition with a side effect cannot be paired safely — refactor it into a pure
  predicate first and report the refactor as a design finding.

## Boundary value points
| Test point | Value |
|---|---|
| MIN, MIN+1 | type or valid-range minimum and one above |
| Nominal | one representative inside the range |
| MAX−1, MAX | one below and at the maximum |
| Just outside | min−1 and max+1 where the interface can receive them |
- Fixed-point or scaled parameters: apply BVA at both the raw integer and the physical
  level; record the scaling factor and offset in the parameter table.
- Signed types: −1, 0, +1 are boundaries even when the valid range is wider.

## Arithmetic risk table
| Risk | Trigger | Expected handling |
|---|---|---|
| Signed overflow | add/sub near INT_MAX or INT_MIN | widen before the operation, or saturate |
| Unsigned wrap-around | subtraction below zero | range-check before subtracting |
| Truncation | wide→narrow assignment | mask or range-check before assigning |
| Sign extension | unsigned→signed cast | avoid; convert via the wider unsigned type |

## Stubs and coverage matrix
```c
static uint32  stub_warning_count;
static boolean stub_warning_last;
Std_ReturnType Rte_Write_Warning_Active(boolean v) {
    stub_warning_last = v; stub_warning_count++; return RTE_E_OK;
}
```
| Decision | Condition | Case (TRUE) | Case (FALSE) | Independently flipped? |
|---|---|---|---|---|
| D1 | C1 | TC-001 | TC-002 | yes |

## Rules
- Never claim MC/DC from a coverage tool's green bar; claim it only from the matrix with
  verified independent-flip pairs.
- Never test only the valid range; the type-range boundaries are where arithmetic breaks.
- Never leave stubs that only ever return success; every stubbed error return needs a case.
- Never emit a case without a pass criterion: return value, side effect, or stub call count.
- Never fake the matrix: a decision that cannot be paired is reported as a gap, not marked
  covered.

## Done when
- Every decision and condition appears in the matrix with TRUE and FALSE cases and the
  independence check passed.
- Every numeric parameter has BVA points at both the valid and the type boundaries.
- Every arithmetic risk has a triggering case and a stated expected handling.
- The suite compiles and runs on the host against the stubs; measured coverage is
  confirmed separately (see c-code-coverage).
