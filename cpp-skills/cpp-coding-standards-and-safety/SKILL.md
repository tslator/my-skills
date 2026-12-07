---
name: cpp-coding-standards-and-safety
description: Use when adopting and enforcing a C++ coding standard or safety-relevant guideline set. Covers guideline selection such as C++ Core Guidelines and MISRA C++, naming and style policy, deviation and waiver processes, tool enforcement mapping, safety-case evidence, review integration. Not for analyzer configuration mechanics (see cpp-formatting-and-static-analysis), vulnerability-specific techniques (see cpp-secure-coding-and-undefined-behavior), pipeline gates (see cpp-ci-cd).
---

# C++ Coding Standards and Safety

## Scope
In: choosing a guideline set, deriving an enforceable project rule set from it, naming and style policy, the deviation and waiver register, mapping every rule to one enforcement route, safety-case evidence, and review integration.
Out (see other skills): clang-format and clang-tidy configuration mechanics → cpp-formatting-and-static-analysis; defect-class techniques such as lifetime, bounds, integer overflow → cpp-secure-coding-and-undefined-behavior; pipeline job layout → cpp-ci-cd; verification plans for safety targets → cpp-embedded-verification; modern-feature adoption policy → cpp-modern-practices; ownership and lifetime design → cpp-raii-and-ownership.

## Workflow
1. **Classify the regime** with the selection table: general product, regulated or safety-relevant, or contributing to an outside project. The regime picks the guideline set; never adopt two mandatory sets without a written conflict mapping.
2. **Pin the set**: record the exact edition (MISRA C++:2023, AUTOSAR C++14 R2.x, or a C++ Core Guidelines commit SHA) under `docs/standards/`. Treat the set as immutable input — the project writes a profile on top, never edits the source rules.
3. **Derive the project rule set**: give each adopted rule a stable ID (`PRJ-0042`), a severity (MUST/SHOULD/NOTE), and a one-line rationale. Rules restating the guideline inherit its rule number as a citation.
4. **Write the naming and style policy once**: one table for types, functions, members, constants, macros. Mechanical layout is delegated to clang-format → cpp-formatting-and-static-analysis; the standard owns only what a formatter cannot express.
5. **Map every rule to exactly one primary enforcement route** (checker, compiler warning, or review checklist). A rule with no route is a documentation bug: fix the mapping or drop the rule. MUST rules in safety regimes may add a second confirming route.
6. **Stand up the deviation register before the first violation** using the schema below. A deviation without ID, scope, approver, and expiry does not exist; code violating a MUST without a registered deviation blocks merge.
7. **Wire safety evidence when regulated**: retain the rule-set version, tool versions, raw gate reports, and deviation approvals per release; artifact handling → cpp-ci-cd.
8. **Integrate review**: generate the reviewer checklist from rules routed to review; every PR cites deviation IDs for exceptions, and reviewers reject unregistered deviations by default.
9. **Verify by random trace**: sample five rules and trace each from the rule set to its enforcement route to one piece of evidence. Any rule that cannot be traced is not enforced.

## Guideline set selection
| Regime | Set | Why |
|---|---|---|
| General product or library | C++ Core Guidelines (pinned commit) | modern idioms, free, maps onto cppcoreguidelines checks |
| Automotive production | AUTOSAR C++14, or MISRA C++:2023 where the customer contract names it | contractually demanded; commercial analyzer support |
| Safety-relevant (IEC 61508, ISO 26262) | MISRA C++:2023 plus a deviation register | auditable rule text, guidance extends to newer standards |
| Contributing to outside OSS | that project's published style | never impose an external set on someone else's tree |

Decision rule: adopt the strictest set your customers or auditors demand; everything else is a project profile layered on top.

## Enforcement mapping
| Rule class | Route | Example |
|---|---|---|
| Mechanical layout | clang-format | indentation, brace placement |
| Naming | clang-tidy readability-identifier-naming | the naming table becomes CheckOptions |
| Defect patterns | clang-tidy or clang-analyzer | uninitialized reads, naked new |
| Semantic rules without a checker | clang-query script or scripted grep in the gate | "no dynamic_cast in the hot path" |
| Judgment rules | review checklist item | "ownership expressed in the type" → cpp-raii-and-ownership |

## Deviation register schema
| Field | Rule |
|---|---|
| ID | DEV-#### , never reused |
| Rule | project rule ID or guideline rule number |
| Scope | file or directory plus rule; never project-wide for a MUST |
| Justification | technical reason the rule cannot be met here, not taste |
| Approved by | named role; two approvers for MUST deviations |
| Expiry | date or release; permanent deviations need auditor sign-off |

The register is append-only: closing a deviation marks it closed with the fixing commit, never deletes the row.

## Safety-case evidence
| Evidence | Produced by | Retain per release |
|---|---|---|
| Pinned rule set plus profile | `docs/standards/` at the release tag | yes |
| Gate reports (formatter, tidy, compiler) | analysis gate → cpp-ci-cd artifacts | yes |
| Register state at release | deviation register file | yes |
| Review records citing rule IDs | PR history | yes |

Evidence must name tool versions; a report from an unpinned analyzer version is not evidence.

## Rules
- Never edit an adopted guideline set; project-specific changes live in the profile and the register only.
- Never merge code that violates a MUST rule without an open deviation ID cited in the change.
- Never keep a rule with no enforcement route; unmapped rules create false assurance.
- Never grant a project-wide deviation for a MUST rule; scope every deviation to named files or directories.
- Never mix two mandatory sets (e.g., MISRA plus AUTOSAR) without a written conflict mapping between them.
- Prefer SHOULD over MUST when the rationale is preference, not safety or correctness; every MUST costs review budget.
- Pin the guideline-set edition and the analyzer versions together; a rule-set upgrade is a reviewed change with its own delta report.

## Done when
- `docs/standards/` contains the pinned set (name plus edition or SHA), the project rule set with stable IDs and severities, and the naming table.
- Every rule row names exactly one primary enforcement route, and every automated route appears in the gate commands owned by cpp-formatting-and-static-analysis.
- The deviation register exists with the schema above, and every open deviation has an approver and an expiry.
- The reviewer checklist matches the set of rules routed to review, and the PR template requires deviation IDs.
- The random-trace check passes: five sampled rules each trace from rule set to route to one evidence artifact.
