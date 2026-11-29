---
name: arch-viewpoints
description: Use when deciding which viewpoints or abstraction levels a diagram set must cover. Covers context, logical, development, runtime, deployment, and data viewpoints and forbidding silent abstraction mixing. Not for tool choice (see arch-tooling-selection), splitting an oversized single diagram (see arch-large-diagrams).
---

# Select Viewpoints and Abstraction Levels

## Scope
In: the purpose brief (question, audience, decision, detail level) and the
evidence model; the output is a named set of viewpoints, one abstraction level
per diagram.
Out (see other skills): tool and notation choice → `arch-tooling-selection`;
splitting one overloaded diagram into linked views → `arch-large-diagrams`;
authoring the chosen view → `arch-diagram-workflow`, which delegates to the
viewpoint-specific notation owner.

## Workflow
1. **Map the decision to viewpoints.** Use the table below; select the minimum
   set that answers the question — usually one or two diagrams, not six.
2. **Fix one abstraction level per diagram.** Before drawing, write the level in
   the diagram's caption or title ("Container view of the billing system").
   An element that belongs to a different level is a signal to split the view
   (see `arch-large-diagrams`).
3. **Declare mixing explicitly.** If a view must mix levels (e.g., a deployment
   node containing services), state the convention in the legend — a box shape
   or border style per level — before drawing, never as an accident of layout.
4. **Name shared identities.** Elements that recur across views get the same
   name in every view; note the shared set so `arch-validate-cross-view` can
   reconcile later.
5. **Verify**: for each selected viewpoint, state in one line which ledger rows
   it renders; a viewpoint with no rows is decoration, and a row with no
   viewpoint is either out of scope or a missing view.

## Viewpoint catalog

| Viewpoint | Answers | Typical elements | Common notation owners |
|---|---|---|---|
| Context | What exists, who uses it | systems, people, boundaries | `arch-c4-landscape-context` |
| Logical | How responsibilities are organized | services, components, domains | `arch-c4-container-views`, `arch-domain-context-maps` |
| Development | How the code is structured | packages, classes, modules | `arch-package-diagrams`, `arch-class-diagrams` |
| Runtime | What happens when it runs | processes, calls, events, state | `arch-sequence-diagrams`, `arch-event-driven-views` |
| Deployment | Where it runs | nodes, regions, clusters | `arch-uml-deployment-views`, `arch-kubernetes-views` |
| Data | What is stored and moved | entities, schemas, flows | `arch-er-diagrams`, `arch-data-lineage-views` |

## Mixing rules

- Context and container levels may share a deck; they may not share a diagram
  without a declared shape convention.
- A deployment view may reference container-view names, but must not introduce
  new logical elements.
- Behavioral views (sequence, state) inherit the element names of the structural
  view they detail; inventing new lifeline names mid-behavior is a mixing
  violation.

## Rules
- Never draw a diagram whose abstraction level cannot be named in its caption.
- Never select a viewpoint the evidence model cannot fill; an empty viewpoint
  means missing evidence (see `arch-evidence-model`) or an out-of-scope question.
- Prefer the standard viewpoint names above; ad-hoc names ("big picture view")
  defeat cross-view validation.
- Do not choose notation or renderer here — that is `arch-tooling-selection`.

## Done when
- Each selected viewpoint has a one-line justification tied to the decision.
- Every diagram in the set has a declared single abstraction level (or an
  explicit legend-declared mixing convention).
- Shared element names across views are listed.
- Every evidence-model row is either assigned to a viewpoint or marked
  out-of-scope with a reason.
