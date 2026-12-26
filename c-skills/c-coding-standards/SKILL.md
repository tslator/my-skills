---
name: c-coding-standards
description: Use when applying MISRA C, CERT C, or a project rule set. Covers rule selection and tool support, deviation and waiver records, enforcement in CI, mapping rules to findings, auditing compliance claims. Not for the underlying undefined-behavior rules (see c-undefined-behavior-and-portability), analyzer configuration (see c-static-analysis), safety-process artifacts (see c-functional-safety), per-rule MISRA C audits and compliant-by-construction coding (see c-code-review-misra).
---

# Coding Standards

A mandated rule set is a contract with an auditor, not a style preference. A compliance claim
is versioned to a rule-set revision, a tool version, and a commit, backed by a deviation register.

## Scope
In: picking and pinning one rule set, mapping analyzer findings onto rule ids, writing and
approving deviations, enforcing compliance in CI, auditing someone else's compliance claim.
Out (see other skills): analyzer selection, configuration and triage → c-static-analysis,
safety-process artifacts and traceability → c-functional-safety, formatting-only rules →
c-formatting-and-linting, the UB rules underneath the rules →
c-undefined-behavior-and-portability, pipeline plumbing → c-ci-cd.

## Workflow
1. **Pick ONE primary rule set** and record it in `docs/compliance.md` at revision level:
   "MISRA C:2012 Amd 3", "CERT C 2024 edition", "Linux kernel coding style". Map secondary sets
   onto it as a cross-reference table; never satisfy two verbatim — they conflict (MISRA Dir 4.11
   discourages the heap, CERT assumes it, kernel style forbids it and mandates cleanup gotos).
2. **Set the deviation policy per category**: Mandatory = zero violations and no deviation exists;
   Required = deviation only with written justification and a named approver; Advisory = recorded.
3. **Wire tools to emit rule ids** (table below) and store the report as a build artifact
   (CSV, JSON, or SARIF) whose header records tool name, version, and rule-set revision.
4. **Open the deviation register** as a committed machine-readable file (`docs/deviations.csv`),
   one row per deviation, plus an in-code tag carrying the row id so the two cannot drift.
5. **Freeze existing findings as a baseline**: changed files must be clean, baseline shrinks.
6. **Verify**: re-run the pinned tool on a sample module and diff against the stored report;
   every register row resolves to a code tag, every tag to a row, no row past its expiry.

## Choosing the rule set
| Set | Structure | Deviation policy | Pick it when |
|---|---|---|---|
| MISRA C:2012 + Amd 1:2016 / Amd 2:2017 / Amd 3:2023 | ~143 Rules (code-level) + 15 Directives (process-level); categories Mandatory / Required / Advisory | Mandatory: no deviation; Required: defeasible by documented deviation; Advisory: record it | an auditor or safety case reads the code |
| CERT C (SEI, 2016 or 2024 edition) | ~80 rules, prefix by control area: INT31-C, MEM34-C, STR31-C, EXP34-C, ARR38-C, FIO30-C; each maps to CWE and to the specific UB or API hazard | severity 1-3, no formal deviation scheme — use the register | untrusted input, security review |
| Linux kernel style (`Documentation/process/coding-style.rst`, `scripts/checkpatch.pl`) | project rules that override generic sets: no heap in most paths, `goto` cleanup ladders, tabs | maintainer judgement; checkpatch is the mechanical gate | kernel modules and kernel-derived trees |
| Own project rule set | one named owner per rule | you define it | only if you can name an owner per rule; otherwise adopt MISRA or CERT and deviate |

Pin the edition: the 2024 CERT C edition renumbered rules, so "CERT C" alone is not auditable.

## Tool support and what each tool proves
| Tool | Rule ids it emits | What a clean run proves |
|---|---|---|
| `cppcheck --addon=misra` | MISRA C:2012 rule ids; built-in `cert-*` ids such as `cert-err34-c` | free and CI-friendly, partial coverage — not compliance |
| `clang-tidy` `cert-*`, `misc-*` | a few CERT checks (`cert-err33-c`, `cert-exp34-c`), `misc-*` hygiene | a cheap CERT subset, not CERT coverage |
| PC-lint Plus (`-misra`) | MISRA rule ids per message, suppression via config and `esym` | mature MISRA coverage; one config per target |
| Helix QAC | full MISRA C:2012 rule set, deviation files (`PRQA S 3211 Exception` … `End Exception`) | the usual evidence source for a safety audit |
| Coverity (MISRA and CERT compliance databases) | findings tagged with rule ids and CWE | one run serves several standards |
| GCC/Clang `-Wall -Wextra -Wpedantic` (plus `-Wconversion -Wsign-conversion -Wstrict-prototypes`) | none | a minority of MISRA rules — never claim compliance from warnings |

## Deviation register
Committed CSV or YAML so CI can diff it:

```csv
id,rule,class,scope,kind,justification,approver,granted,expires,status
DEV-0142,MISRA C:2012 Rule 17.7,required,src/parser.c:read_token,temporary,"Return value is the byte count already checked by the caller loop invariant; re-checking duplicates the check",A.Neumann,2026-03-11,2026-09-01,open
DEV-0151,CERT C:2016 MEM34-C,advisory,src/buf.c:buf_new,permanent,"Zero-size allocation is unreachable: len is validated non-zero at src/buf.c:88",A.Neumann,2026-03-11,,open
```

- `class` is the MISRA category; a Mandatory rule never appears here — a Mandatory violation is
  a defect, not a deviation.
- `scope` is a file, a function, or a line range. Never "project-wide", never a glob.
- `justification` says why this code is safe; "the rule does not fit us" is not one.
- `expires` is required for `temporary`, blank only for `permanent`.
- The in-code tag carries the id: `/* dev:DEV-0142 MISRA 17.7 — byte count checked by caller */`.
  Suppressions carry it too (`PRQA S 3211 Exception`, `/*lint -e759 */`, `// NOLINT(cert-err33-c)`,
  `// cppcheck-suppress cert-err34-c`) or the row is unenforceable.

## Enforcement in CI
- The compliance report is a build artifact stored per commit; a claim with no report is unverified.
- Changed files introduce zero new rule ids; the frozen baseline only shrinks, any increase fails.
- An expired `temporary` deviation fails the build; renewal is a new row with a new approver.
- Fail on a tool-version or rule-set-revision mismatch against `docs/compliance.md`, and on an
  analyzer internal error (`cppcheck --error-exitcode=1`), not only on findings.

## Auditing a compliance claim
A claim reads: "compliant with MISRA C:2012 Amd 3 using Helix QAC 3.14.2 at `<sha>`, 41 open
deviations". To audit it:
1. Sample-audit every safety-relevant module plus a random 10% of the rest; diff the re-run
   against the stored report.
2. Diff register against code in both directions: row → tag, tag → row.
3. Check tool version and rule-set revision match the claim and that the committed analyzer
   config was used — a different config is a different claim.
4. Confirm zero Mandatory violations and every Required deviation has an approver and date.
5. Re-check the UB-shaped rules first (MISRA Rule 1.3, CERT INT31-C and EXP34-C): a deviation
   there is a defect report, not a waiver — see c-undefined-behavior-and-portability.

Under a safety standard the rule set is one means of meeting the coding requirements: the register
and report are the safety-case evidence, and process obligations live in c-functional-safety.

## Rules
- Never claim compliance without rule-set revision, tool, tool version, and commit.
- Never deviate from a Mandatory rule; fix it or drop the claim.
- Never write a project-wide or glob scope, and never suppress a rule id without a row.
- Never satisfy two rule sets verbatim: one primary set, others mapped onto it.
- Never renew an expired deviation in place; create a new row.
- Never make a formatting-only finding (brace, indent, line length) a standards deviation.

## Done when
- `docs/compliance.md` names one primary rule set with revision, pinned tool and version, and
  the per-category deviation policy.
- `docs/deviations.csv` parses; every row has all fields, no scope exceeds a function or line
  range, and no `temporary` row is past `expires`.
- CI fails on a new deviation in changed files, a baseline increase, an expired deviation, a
  tool-version mismatch, or an analyzer crash.
- Every in-code tag resolves to a register row and every row to at least one tag.
- A sample re-run with the pinned tool reproduces the stored report modulo timestamps.
