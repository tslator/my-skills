---
name: c-functional-safety
description: Use when developing to a safety standard. Covers IEC 61508, ISO 26262, and DO-178C workflow expectations, requirement-to-test traceability, tool qualification and compiler choice records, freedom from interference, review and verification evidence, deviation handling with coding standards. Not for the coding-rule mechanics (see c-coding-standards), general testing (see c-unit-testing), MC/DC and boundary test-case design (see c-safety-test-design).
---

# Functional Safety

## Scope
In: the process and evidence a C codebase must produce to be developed under a safety
standard — traceability, tool qualification records, partitioning, verification evidence.
Out (see other skills): the coding rules themselves → c-coding-standards, test structure →
c-unit-testing and c-embedded-testing, analyzer configuration → c-static-analysis, review
technique → c-code-review, timing guarantees on Linux → c-linux-realtime.

## Standards at a glance
| Standard | Levels | What it demands of the C code |
|---|---|---|
| IEC 61508 (industrial) | SIL 1-4 | coding standard, review independence, structural coverage by level, tool error management |
| ISO 26262 (road) | ASIL A-D | MISRA-C as the usual means of compliance, MC/DC at ASIL D, freedom from interference in partitioned software |
| DO-178C (air) | DAL A-E | objectives across planning/requirements/design/coding/tests, MC/DC at DAL A, tool qualification by class |

Pick the standard first; the level (SIL/ASIL/DAL) sets how much evidence and how much review
independence is required. Do not invent a hybrid: each standard has its own vocabulary, and an
auditor reads the vocabulary, not your intent.

## Workflow
1. **Bound the safety case.** Decide which files, libraries, and processes are safety-relevant
   and write the boundary down. Shrinking the certified surface (a small safety monitor plus a
   library boundary) is cheaper than qualifying a large one.
2. **Write safety requirements as testable "shall" statements** with an id, and give each one a
   verification method (test, analysis, review, similarity) and an acceptance criterion.
3. **Allocate each requirement to a design element and to code**, and record the mapping in the
   repo, not in a spreadsheet nobody can diff.
4. **Implement to the mandated rule set** (see c-coding-standards) with deviations recorded as
   formal records, and keep the code free of the constructs the level forbids.
5. **Verify at the level's rigour**: requirements-based tests first, then structural coverage to
   the required metric, then negative robustness tests.
6. **Generate the evidence from the build**, not by hand: every artifact an auditor reads should
   be reproducible from a tagged commit with pinned tools.
7. **Audit the claims**: sample a requirement, follow it to code, to test, to the executed
   result. A trace that stops anywhere is a finding against you, not the auditor.

## Traceability
- The chain is `hazard → safety requirement → software requirement → design element → source →
  test case → executed result`. Every link must be bidirectional: forward for completeness,
  backward to find code with no requirement behind it.
- Untraceable code is the usual finding. Either it implements a requirement (add the link) or it
  is dead (delete it) or it is infrastructure (declare it as such and justify).
- Keep the matrix machine-readable and diffable (CSV or YAML in the repo, generated from test
  metadata and annotations where possible), and fail CI when a new source file or public
  function has no requirement id.
- A requirement that only one test covers, written after the code, is a reverse-engineered
  requirement — flag it in review (see c-code-review).

## Tool qualification and the compiler
- A compiler is a tool whose output can introduce an error, so it needs a record: either use a
  compiler with an existing qualification kit (vendor TQS / safety manual), or perform
  qualification-by-use, or reduce the requirement by restricting the language subset and
  proving the restriction with static analysis.
- Record exactly: compiler and version, target, every flag used, the optimisation level, and the
  language subset. A different `-O` level is a different qualified configuration — the release
  build must use the qualified flags and nothing else (see c-compiler-linker-usage).
- Keep the toolchain pinned (container image or buildroot revision) so a rebuild years later
  produces the same binary; note the tool class per standard (TCL/QAL by name) in the record.
- Treat every other generator as a tool too: code generators, the test harness, the static
  analyzer, the coverage tool. Each needs either qualification or a verification of its output.

## Freedom from interference
- Partition by space and time: separate memory regions (MPU/PMA or separate processes), bounded
  execution windows, and no shared mutable state across partitions.
- Prove the partition statically (linker sections, MPU configuration reviewed) and dynamically
  (a partition that can write another's memory fails a test, not an audit).
- Ban the constructs that break temporal partitioning in C: unbounded loops, recursion,
  priority-inverting lock usage, and dynamic allocation in a safety partition (fragmentation
  and unbounded worst-case allocation time). Use static or pool allocation with a fixed budget.
- Shared libraries and the C runtime are part of the analysis: a `printf` in a safety partition
  pulls in the whole locale and heap machinery. Provide a bounded replacement or remove it.

## Verification evidence
- Requirements-based tests dominate: for each requirement, a test whose pass criterion is
  written before the code. Structural coverage (see c-code-coverage) is a completeness check on
  those tests, never a substitute; MC/DC at the top level requires each condition to be shown
  to affect the outcome independently, which drives the code shape back into review.
- Reviews are evidence: record reviewer, reviewed revision, date, and the disposition of every
  comment. An approval with no record did not happen (see c-code-review).
- Static analysis output, coverage reports, deviation register, and the traceability matrix are
  artifacts of the build that produces the binary; store them with the release, versioned to the
  same tag.
- Negative and robustness testing: fault injection at the interface, input ranges beyond the
  specification, and a documented response for each failure the design claims to handle.

## Deviations and changes
- A deviation from the coding standard is a formal record (rule, scope, justification,
  approver, expiry) — see c-coding-standards — and it must name the safety argument that makes
  it acceptable, not the inconvenience of fixing it.
- Any change to safety-relevant code requires impact analysis: which requirements, tests, and
  qualified tool configurations are affected, and what must be re-verified. Record the analysis
  with the change, not afterwards.
- Never close a finding by lowering a requirement or deleting a test; that is a change to the
  safety case and needs the same approval as one.

## Rules
- Never claim compliance for code that has no requirement id and no executed test result.
- Never ship safety-relevant code built with flags outside the qualified configuration.
- Never put dynamic allocation, recursion, or unbounded loops in a partition that must be
  temporally analysable.
- Never let a partition reach another partition's memory through a shared pointer or a shared
  library's static state.
- Never hand-write evidence that the build could generate; unverifiable artifacts get rejected.
- Never treat a coding-standard waiver as a safety-case waiver; they are two records.

## Done when
- Every safety-relevant source file and public function traces to a requirement and to at least
  one executed test result, in both directions.
- The compiler, its version, and its exact flags are recorded in a qualification or
  qualification-by-use record matching the release build.
- Structural coverage meets the level's metric, with every uncovered item justified.
- The deviation register is complete, unexpired, and each entry names a safety argument.
- Partitioning (memory and time) is documented and demonstrated by a test, not only by review.
