---
name: arch-diagram-workflow
description: Use when asked to produce architecture diagrams without a fully specified plan. Orchestrates purpose, evidence model, viewpoints, tooling selection, acceptance criteria, authoring, and validation skills into a profile-selected diagram set. Not for a single known purpose concern (see arch-diagram-purpose).
Depends-on: arch-diagram-purpose
---

<!-- skill-type: orchestrator -->

# Diagram Workflow Orchestrator

## Scope
In: a diagram request with no fully specified plan — collect inputs once,
apply sub-skills in dependency order, verify the set, report.
Out (see sub-skills): all content detail — notation semantics, tool syntax,
validation mechanics — is owned by the skills referenced below, not here.

## Workflow
1. **Collect inputs once** (arch-diagram-purpose): audience, the question
   the diagrams must answer, system scope, evidence available, deadline
   medium (docs/deck/ticket). Infer what the request already implies; ask
   the rest in one round. Sub-skills must not re-ask these inputs.
2. **Build the evidence model** (arch-evidence-model): inventory sources,
   grade claims supported/inferred/speculative before drawing.
3. **Choose viewpoints** (arch-viewpoints): select the minimum view set that
   answers the question; split per `arch-large-diagrams` rules if a view
   would exceed readability.
4. **Select tooling** (arch-tooling-selection): free/open-source renderers
   per view — PlantUML primary for UML-family views, Mermaid the fallback when
   PlantUML is unavailable (see `arch-tooling-selection`); licensing per
   `arch-asset-licensing`; environment pins per `arch-reproducible-rendering`
   when output must be stable.
5. **Set acceptance criteria** (arch-acceptance-criteria): formats, legibility
   bar, labeling rules (assumptions, proposed vs current), and what "done"
   means per diagram.
6. **Author** via the notation skills chosen in step 3 (e.g.,
   arch-c4-container-views, arch-sequence-diagrams, arch-er-diagrams) and
   the tool skills chosen in step 4 (e.g., arch-mermaid-design-diagrams,
   arch-plantuml, arch-d2).
7. **Validate the set**: arch-validate-syntax-rendering (gate),
   arch-validate-notation-semantics (meaning), arch-validate-cross-view
   (agreement), arch-review-assumptions (speculative content), plus
   arch-validate-implementation-evidence when code/config was supplied.
8. **Deliver**: formats per `arch-export-formats`, docs wiring per
   arch-diagram-docs-integration, versioning per
   arch-diagram-source-control; report views produced, evidence gaps, and
   open assumptions.

## Profiles
`arch-diagram-purpose` is required by every profile and is the only taxonomy
prerequisite. All other listed skills are **required or optional profile
dependencies**, not installation prerequisites. A narrowed single-tool or
single-notation request is **routing** to its exact owner.

- **explain**: required — arch-diagram-purpose, arch-viewpoints,
  arch-tooling-selection, the selected notation/tool skills, and
  arch-validate-syntax-rendering. Optional — arch-evidence-model and
  arch-export-formats when provenance or a reusable deliverable matters. Gate:
  the selected view renders legibly and answers the stated question.
- **review**: required — arch-diagram-purpose, arch-evidence-model, and every
  applicable validator in step 7. No authoring or export handoff is required. Gate:
  findings identify a violated criterion or evidence claim; no regenerated
  artifact is claimed.
- **document** (default): required — every workflow step, including the applicable
  licensing, reproducible-rendering, export, docs-integration, and source-control
  owners. Gate: every view renders, validates, and is linked from the selected
  documentation surface.
- **generate-from-code**: required — steps 1–5,
  arch-generate-from-inputs instead of manual authoring, every applicable step-7
  validator, and step-8 delivery skills. Gate: each generated claim traces to
  supplied code/config and passes the durable-set checks.

## Rules
- Never inline notation or tool syntax owned by a sub-skill in this skill
  or in the produced set beyond what sub-skills prescribe.
- Never skip step 2 in document/generate-from-code profiles; unverified
  sets fail step 7 anyway.
- Never run more views than the question needs (step 3 is a budget).
- If a required profile skill is unavailable, stop at that handoff and report the
  blocked profile. Do not silently recreate its owned syntax or semantics.

## Done when
- Every produced view traces to the viewpoint choices and acceptance criteria
  required by the profile and passes that profile's validation checks.
- The report lists views created, evidence gaps, and remaining assumptions
  with confirmation paths, plus blocked or not-applicable handoffs.
