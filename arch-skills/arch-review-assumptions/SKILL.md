---
name: arch-review-assumptions
description: Use when auditing existing diagrams for speculative, inferred, or stale content. Covers identifying missing evidence and labeling proposed designs separately from current-state diagrams. Not for extraction during creation (see arch-evidence-model), systematic evidence comparison (see arch-validate-implementation-evidence).
---

# Review Assumptions and Unsupported Detail

## Scope
In: an existing diagram (any age, any author) audited for what it asserts
without support: speculation presented as fact, inferred dependencies,
stale elements, and unlabeled proposals.
Out (see other skills): building the evidence ledger while creating →
`arch-evidence-model`; diffing against a pinned evidence set →
`arch-validate-implementation-evidence`; notation correctness →
`arch-validate-notation-semantics`.

## Workflow
1. **Read the diagram as a set of claims.** Every element, edge, label,
   number, and boundary is an assertion. List them — especially the quiet
   ones: protocol labels, ownership notes, "the" in a name (implies
   uniqueness), version numbers, and confident solid arrows.
2. **Grade each claim:**
   - `supported` — has a cited source (doc, code, config, named person);
   - `inferred` — plausible derivation, no direct source (the arrow that
     "must" exist because both ends exist);
   - `speculative` — invented for completeness (the box everyone draws);
   - `stale` — was true, source says otherwise now (retired service, old
     protocol);
   - `unverifiable` — no source exists to check (urban legend components).
3. **Hunt the classic suspects**: generic middleware boxes ("API Gateway"
   nobody can point to), bidirectional arrows that are two guesses, SLA/
   latency numbers with no source, org-chart ownership copied from a wiki,
   and diagrams that match a blog post template more than the system (see
   `arch-evidence-model` for what support looks like).
4. **Check current-vs-proposed labeling.** A current-state diagram
   containing aspirational elements without labels is the most damaging
   defect here — it teaches falsehoods confidently. Proposed content must be
   visually separated and labeled (see `arch-current-future-state`).
5. **Annotate the diagram, don't redraw it silently.** Apply the project's
   assumption vocabulary (dashed = inferred, `?` = unverifiable, footnote
   links to sources) so downstream readers inherit the epistemic status
   (see `arch-visual-conventions`).
6. **Produce the assumption register**: `claim | grade | what would confirm
   it | owner to ask`. The register drives follow-up questions; small enough
   to act on, specific enough to answer (see `arch-diagram-purpose` for who
   can answer).
7. **Verify**: re-read the annotated diagram — no solid, unlabeled claim
   remains that graded below `supported`.

## Register template

| Claim | Grade | Confirm by | Ask |
|---|---|---|---|
| payments → fraud-svc | inferred | code search | payments team |
| "API Gateway" box | speculative | infra inventory | platform team |
| RPO 15m on ledger-db | unverifiable | SLA doc | SRE lead |
| legacy-ftp retired | stale | deploy history | ops |

## Rules
- Never delete a suspect element silently; grade it, annotate it, register
  it (steps 5–6).
- Never grade your own recent work as `supported` without a citation
  (freshness bias; see `arch-evidence-model`).
- Never let an unlabeled proposed element survive in a current-state view
  (step 4).
- Never turn the register into a vague worry list; every row names a
  confirmation path (step 6).

## Done when
- Every claim on the diagram carries a grade.
- Assumption styling is applied per the project vocabulary.
- The register lists each non-supported claim with a confirmation path.
- Current-state vs proposed separation is explicit.
