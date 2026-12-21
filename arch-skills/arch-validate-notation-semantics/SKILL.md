---
name: arch-validate-notation-semantics
description: "Use when reviewing whether notation is correct: arrow direction, multiplicity, containment, state transitions, and legends. Covers separating automated checks from manual review and reviewing UMLet sketch fidelity without assuming the tool enforces UML correctness. Not for syntax and render gating (see arch-validate-syntax-rendering), cross-view reconciliation (see arch-validate-cross-view)."
---

# Validate Notation and Relationship Semantics

## Scope
In: a rendered diagram (or its source) reviewed for notation correctness —
do the arrows, multiplicities, containment, and transitions mean what the
notation claims?
Out (see other skills): parse/render gating → `arch-validate-syntax-rendering`;
agreement between sibling views → `arch-validate-cross-view`; agreement with
code → `arch-validate-implementation-evidence`.

## Workflow
1. **Identify the notation the diagram claims** (UML class, C4, ER crow's
   foot, DFD Yourdon, ArchiMate…). Review against that grammar only; a
   diagram that claims no notation gets legend-consistency review instead
   (see `arch-visual-conventions`).
2. **Run the automated portion where it exists**: PlantUML rejects some
   illegal UML; Archi enforces legal ArchiMate relationships; ER tools check
   cardinality syntax. Record what the tools actually checked — most render
   errors are syntax, not semantics (see `arch-validate-syntax-rendering`).
3. **Manual review checklist — the semantic core:**
   - *arrow direction*: does each arrow point the way the relationship
     actually runs (dependency → depended-on; call → callee)?
   - *relationship kind*: composition vs aggregation vs association — is the
     lifecycle claim real (see `arch-class-diagrams`)?
   - *multiplicity/optionality*: do both ends match the domain rule?
   - *containment*: does nesting mean membership in exactly the thing drawn?
   - *state transitions*: every transition evented and guarded where needed
     (see `arch-state-machine-diagrams`);
   - *fork/join balance, DFD balance*: structural well-formedness (see
     `arch-activity-diagrams`, `arch-data-flow-diagrams`).
4. **UMLet and free-form tools get zero benefit of the doubt.** UMLet (and
   Excalidraw/diagrams.net) draw whatever you place — a rendered diamond
   proves nothing. Sketch fidelity review means checking each drawn element
   against the notation grammar by hand, and confirming the drawing actually
   matches the intended UML construct, not just that it looks like one (see
   `arch-umlet-authoring`).
5. **Legend audit**: every shape, line style, and color used appears in the
   legend, and every legend entry appears in the diagram; unused legend
   entries and unexplained marks both fail (see `arch-visual-conventions`).
6. **Record findings as notation defects with rule citations** ("filled
   diamond on Order→Line but Line outlives Order — should be aggregation"),
   not vibes; fixes go to the owning notation skill's rules.
7. **Verify**: two reviewers on the checklist for high-stakes diagrams;
   disagreements resolved against the notation spec, not seniority.

## Automated vs manual split

| Check | Automated? |
|---|---|
| parse/renders | yes (see `arch-validate-syntax-rendering`) |
| illegal relationships (Archi, some PlantUML) | partial |
| arrow direction vs intent | manual |
| multiplicity truth | manual (or see `arch-validate-implementation-evidence`) |
| legend completeness | semi (text diff of legend vs styles used) |

## Rules
- Never infer semantic correctness from a successful render — renderers are
  permissive by design (step 4).
- Never mark a notation defect "cosmetic" if it changes meaning (composition
  vs aggregation is not cosmetic).
- Never review semantics on an unpinned render (see `arch-validate-syntax-rendering`).
- Never reconcile cross-view naming here; that is its own pass (see
  `arch-validate-cross-view`).

## Done when
- The claimed notation is named and every checklist category reviewed.
- Tool-enforced vs manually reviewed checks are recorded separately.
- Every finding cites the notation rule it violates.
- Legend and diagram match exactly in both directions.
