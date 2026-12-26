---
name: c-code-review-misra
description: "Use when auditing C code against MISRA C or writing new MISRA-compliant C. Covers violation review with rule IDs and categories, compliant-by-construction development, deviation records, C:2023-versus-C:2025 deltas, and a paraphrased rule index. Not for general defect review (see c-code-review), rule-set selection and CI enforcement (see c-coding-standards), BARR-C audits (see c-code-review-barr), analyzer configuration (see c-static-analysis)."
---

# MISRA C Code Review

## Scope
In: auditing a C translation unit against MISRA C:2025 (or C:2023) — findings with rule IDs,
categories and fixes; writing new code that is compliant by construction; deviation records;
C:2023-versus-C:2025 deltas.
Out (see other skills): general defect review of a diff → c-code-review, rule-set selection,
CI enforcement and the deviation register → c-coding-standards, BARR-C audits →
c-code-review-barr, analyzer configuration and triage → c-static-analysis, safety-process
artifacts → c-functional-safety.

## Workflow
1. **Pin the target revision first**: MISRA C:2025 or C:2023, the C dialect, and the ASIL
   context; state it in the report header. A compliance claim without a revision is meaningless.
2. **Pick the mode from the input**: existing code → Review; a spec for new code → Develop;
   "review and rewrite" → Review first, then Develop.
3. **Review the whole translation unit you can see**, not only the lines asked about; note
   when you widened scope.
4. **Order findings by risk**: undefined behavior (Dir 1.1, Rule 1.3), essential type model
   (10.x), pointer conversions (11.x), control flow (14.x–16.x), then the rest.
5. **Report each finding** as: rule ID with revision, category (Mandatory/Required/Advisory),
   location, why it fires, and a corrected version — or a deviation candidate with a record.
6. **Self-check before returning**: re-verify each finding's rule number and category, and
   that no "corrected version" introduces a new violation; state what could not be verified
   without the build, the full project, or a licensed copy of the standard.
7. **Verify**: where an analyzer is configured (see c-static-analysis), reproduce each
   finding class with it; a manual-only pass is not an auditable compliance claim.

## High-frequency rule groups
| Group | What fires most |
|---|---|
| Essential type model (10.x) | signed/unsigned mixing without an explicit cast; narrowing conversions; controlling expressions not essentially Boolean (14.4) |
| Pointer conversions (11.x) | casts between unrelated object pointers (11.3); implicit pointer truthiness — compare explicitly against NULL (11.11, new in C:2025) |
| Control flow (14.x–16.x) | ill-formed loops (14.2); missing switch `default`; fall-through without a comment |
| Declarations (8.x) | tentative definitions in headers (8.18, new); file-scope objects that belong at block scope (8.19, new); missing `static` on internal symbols |
| Side effects (13.x) | side effects inside `sizeof` (13.6); evaluation-order dependence |
| Standard library (21.x) | dynamic memory (21.3); `<stdio.h>` in production code (21.6); reserved identifiers |
| Resources (22.x) | the Amd4 multithreading rules 22.11–22.20 wherever the project uses threads |

## Develop mode
Write code compliant from the first line: fixed-width types; promote before arithmetic on
narrow types; `(x != 0U)` not `(x)`; every `switch` has a `default`; no `goto`, VLAs,
recursion, or dynamic memory in ASIL code; `static` on all internal symbols; read only the
last-written union member (19.3, new). Mark an intentional deviation inline:
`/* MISRA C:2025 Rule X.Y deviation: <reason> */`

## Deviation record
Required and Advisory findings may be deviated with a written record; Mandatory may not:
```
DEV-<RuleID>-<Seq>: rule with revision, category, file:line, justification, residual risk,
compensating measures (review, extra tests), approver, expiry review date.
```
File the record in the register owned by c-coding-standards; this skill produces the entry.

## C:2025 versus C:2023
New in C:2025: Rules 8.18, 8.19, 11.11, 19.3. Rule 15.5 (single exit) is disapplied — a
project under ISO 26262 may still enforce single-exit as its own rule. 69 guidelines were
refined in wording or scope. When a project pins C:2023, surface these deltas explicitly in
the report. The full identifier index with categories and status flags is in
[the rule index](references/rules.md).

## Rules
- Never cite a rule without its revision ("MISRA C:2025 Rule 11.3", never bare "MISRA").
- Never reproduce normative text of the standard in findings or reports — cite the
  identifier and paraphrase the intent; the licensed copy is authoritative.
- Never propose a deviation for a Mandatory rule; fix it.
- Never mark a finding fixed without re-checking that the fix introduces no new violation.
- Never claim full compliance from manual review alone — the analyzer run is what makes the
  claim auditable (see c-static-analysis).

## Done when
- Every finding carries rule ID with revision, category, location, and a fix or a deviation
  record; no Mandatory violation is left open.
- The report states the pinned revision, the scope reviewed, and what could not be verified.
- Deviation records match the register format owned by c-coding-standards.
- New code passes the checklist: type model, control flow, pointers, banned constructs.
