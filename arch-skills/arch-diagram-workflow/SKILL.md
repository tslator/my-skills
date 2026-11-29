---
name: arch-diagram-workflow
description: Use when asked to produce architecture diagrams without a fully specified plan. Orchestrates purpose, evidence model, viewpoints, tooling selection, acceptance criteria, authoring, and validation skills into a complete diagram set. Profiles: explain, review, document, generate-from-code. Not for a single known concern (use the matching skill).
Depends-on: arch-diagram-purpose; arch-evidence-model; arch-viewpoints; arch-tooling-selection; arch-acceptance-criteria
---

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
- **explain** (one-off illustration for a question): steps 1, 3, 4, 6;
  validation limited to render check.
- **review** (diagram already exists, critique wanted): steps 1–2, then 7
  directly on the supplied artifact; authoring skipped.
- **document** (durable set for the repo, default): all steps.
- **generate-from-code** (inputs are code/schema/manifests): steps 1–5,
  then arch-generate-from-inputs in place of step 6, then 7–8.

## Rules
- Never inline notation or tool syntax owned by a sub-skill in this skill
  or in the produced set beyond what sub-skills prescribe.
- Never skip step 2 in document/generate-from-code profiles; unverified
  sets fail step 7 anyway.
- Never run more views than the question needs (step 3 is a budget).
- If a referenced sub-skill is not installed, perform its step from your own
  knowledge and flag the gap in the report.

## Done when
- Every produced view traces to a viewpoint choice and an acceptance
  criterion, and passes the validation checks the profile requires.
- The report lists views created, evidence gaps, and remaining assumptions
  with confirmation paths.
