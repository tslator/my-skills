---
name: c-code-review-barr
description: Use when auditing C source against BARR-C:2018 and producing rule-specific findings. Covers the standard's general, comment, whitespace, module, type, procedure, variable, and statement rules, finding reports, and approved deviations. Not for general C defect review (see c-code-review), cross-standard compliance programs (see c-coding-standards), formatter configuration (see c-formatting-and-linting).
---

# BARR-C C Code Review

## Scope
In: auditing C source and project configuration against BARR-C:2018; mapping findings to rule IDs;
classifying mandatory, preferred, and customizable requirements; identifying documented deviations;
and producing traceable review reports.
Out: general correctness and lifetime analysis → c-code-review, MISRA/CERT or cross-standard
compliance programs → c-coding-standards, mechanical formatting setup → c-formatting-and-linting,
comment editing → c-comment-authoring.

## Workflow
1. **Establish the review record.** Record the commit or snapshot, file set, target toolchain,
   selected C language edition, project BARR-C quantity overrides, and approved deviation register.
2. **Load the lookup.** Resolve every candidate against
   [BARR-C:2018 lookup](references/barr-c-2018.yaml). Use the rule ID, printed page, enforcement
   class, checks, and remediation fields. The lookup is concise review guidance, not the PDF.
3. **Define scope.** Include project-owned `.c` and `.h` files. Exclude generated, vendored, or
   third-party files unless the user explicitly includes them. Record any excluded platform code.
4. **Audit in rule groups.** Read the general, comment, whitespace, module, data type, procedure,
   variable, and statement sections. Follow candidate evidence in the lookup, not keyword memory.
5. **Resolve context.** Use target headers, build flags, call graphs, and data-layout evidence for
   platform-dependent rules. Mark volatile, ISR, bit-field, padding, and fixed-width conclusions
   not-assessable when target evidence is missing.
6. **Classify findings.**
   - **Violation:** the rule says `shall` or `shall not` and the code contradicts it.
   - **Warning:** a `preferred`, advisory, or project-customizable practice is not met.
   - **Concern:** evidence is incomplete or the risk depends on context not established.
   - **Deviation:** a violation is documented and approved at the project or exact code scope.
   - **Not-assessable:** target, configuration, or source evidence is unavailable.
7. **Write the report.** Group by severity, list rule ID, exact file and line, concrete evidence,
   risk, remediation, confidence, and deviation status. Separate "zero findings" from "not assessed."
8. **Verify coverage.** Report which rule groups and files were reviewed, and list the platform
   evidence that was unavailable. Never turn the report into a BARR-C compliance certificate.

## Finding format
Use this shape for every actionable finding:

```text
[VIOLATION] Rule 7.2.a
Location: src/device.c:42
Evidence: result is read in the return expression before any assignment on this path.
Risk: The result has implementation-dependent or uninitialized value.
Remediation: Initialize result or assign it on every path before use.
Deviation: None found.
Confidence: high
```

Use [finding report template](references/finding-report.md) for the complete Markdown
and machine-readable report structure.

Do not cite a rule for which the lookup entry is absent or ambiguous. Add a concern if exact
standards text or target behavior is needed. Record a code-level deviation only with the approver
and rationale; a reviewer preference is not a deviation.

## Reporting categories
- **Violation:** concrete contradiction of mandatory language.
- **Warning:** unmet preferred practice or reasonable custom quantity.
- **Concern:** likely issue requiring missing project or platform context.
- **Deviation:** approved but disclosed exception, scoped to the exact file, function, or line.
- **Not-assessable:** no conclusion should be drawn from the available evidence.

The summary must state counts and scope. Include `No finding` only for reviewed rules and files,
never for the entire standard. The PDF or project-local standards copy remains the authority for
ambiguous normative wording.

## Rules
- Always use rule IDs from the lookup; never infer an ID or invent a new rule number.
- Never downgrade a mandatory violation merely because a tool cannot prove its runtime impact.
- Never report formatting preferences as deviations; customize them at project level.
- Never treat volatile as thread synchronization or prove layout without target evidence.
- Never claim BARR-C compliance from source review alone.
- Never package or quote the PDF in public output without distribution approval.
- Distinguish unassessed rules from rules for which no finding was found.

## Done when
- Scope and target assumptions are recorded.
- Reviewed files and rule groups are listed.
- Every finding has a rule ID, location, evidence, impact, remediation, confidence, and status.
- Mandatory, preferred, concern, deviation, and not-assessable classes are used consistently.
- Project quantity overrides and deviations are checked, not guessed.
- The report does not claim full compliance or omit major evidence gaps.
