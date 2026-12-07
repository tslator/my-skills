---
name: arch-domain-driven-design
description: Use when domain concepts and their relationships must be modeled before or during implementation. Covers domain modeling, ubiquitous language, model distillation, and prototyping in parallel with design. Not for drawing the resulting context map (see arch-domain-context-maps), diagram authoring (see arch-diagram-workflow).
---

# Domain-Driven Design Process

Model the problem domain first, prototype alongside the model, and distill
ruthlessly: the best design is the one with the fewest concepts that still
solves the problem.

## Scope
In: eliciting domain concepts and relationships, building a ubiquitous
glossary, running a crude prototype in parallel with the model, distilling
(cutting) concepts, and recording the resulting domain model.
Out (see other skills): bounded-context map diagrams →
arch-domain-context-maps; full design document interview →
arch-software-design-interview; executable Given/When/Then specs and their
language discipline → python-behavior-driven-development; class-level
structure → arch-class-diagrams.

## Workflow
1. **Zoom out**: list every domain concept the problem statement implies,
   as broadly as possible. Do not filter yet.
2. **Relate concepts**: for each pair that interacts, state the
   relationship in one sentence ("an Enrollment links a Student to a
   Course"). Where a sentence is awkward, the concept boundary is wrong —
   split or merge it.
3. **Build the glossary**: one line per kept concept, phrased in the
   domain expert's words (ubiquitous language). Code names, ticket titles,
   and later diagrams must reuse these exact terms.
4. **Prototype in parallel**: start a crude implementation of the riskiest
   concept while the model is still forming. Technical limitations found in
   the prototype feed back into the model; domain insights change the
   prototype. Never finish the model before touching code.
5. **Distill the model**: remove concepts that no current requirement
   exercises. Record each cut with its reason — a cut concept is the top
   candidate for a future extension, not a mistake.
6. **Zoom in for build order**: which concept must exist before others can
   be tested? Order implementation so the core model runs end-to-end
   soonest.
7. **Verify**: every glossary term appears in the prototype or is marked
   deferred; every prototype entity appears in the glossary.

## Distillation checklist
- Concept exists only "for generality" with no current user story → cut.
- Two concepts always change together → merge.
- A concept nobody on the team can define in one sentence → split or cut.
- The prototype never constructs the object → cut.
- Renaming a concept to the expert's word makes relationships obvious →
  rename everywhere, including code.

## Rules
- Never let the glossary and the code diverge: a term renamed in one is
  renamed in the other in the same change.
- Never complete the full model before producing the prototype; design and
  implementation are parallel activities, not phases.
- Prefer removing concepts over adding abstractions to accommodate them.
- Record every distilled (cut) concept and its reason; do not silently
  delete domain analysis.
- Do not draw diagrams here; hand the model to arch-domain-context-maps or
  arch-class-diagrams when a picture is requested.

## Done when
- A ubiquitous glossary exists with one-line definitions per concept.
- A crude prototype runs that exercises the core concepts end to end.
- Every cut concept is recorded with its distillation reason.
- Build order is stated, with the testable core first.
- Glossary and prototype naming agree (spot-check three terms).
