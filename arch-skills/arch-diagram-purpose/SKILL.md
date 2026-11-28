---
name: arch-diagram-purpose
description: Use when a diagram request leaves the question, audience, or required detail unclear. Covers identifying the architectural question, intended readers, decision to support, and level of detail before any notation or renderer is chosen. Not for viewpoint choice (see arch-viewpoints), tool choice (see arch-tooling-selection), evidence extraction (see arch-evidence-model).
---

# Define Diagram Purpose and Audience

## Scope
In: the architectural question, the intended readers, the decision the diagram
supports, and the required detail level.
Out (see other skills): viewpoint choice → `arch-viewpoints`; notation and tool
choice → `arch-tooling-selection`; fact extraction from inputs →
`arch-evidence-model`; done-criteria → `arch-acceptance-criteria`.

## Workflow
1. **Restate the question in one sentence.** Name what the reader must understand
   after 30 seconds ("a new backend hire must find where request validation
   happens"). If this sentence cannot be written, ask the requester — this is the
   one question always worth asking.
2. **Name every audience.** For each reader class (developer, architect, ops,
   product, executive, auditor, external) record:
   - the vocabulary they share with you,
   - what they will decide using the diagram,
   - what will confuse them (internal jargon, missing context, abstraction jumps).
3. **Name the decision.** A diagram exists to support a decision: approve a
   design, scope work, debug an incident, onboard someone, satisfy an audit.
   Write it down; it caps the required detail.
4. **Fix the detail level.** Choose the coarsest level that still supports the
   decision:
   - decision about *system boundaries or stakeholders* → context level,
   - decision about *service or data ownership* → container level,
   - decision about *code structure* → component or class level.
   More detail than the decision needs is noise; less is hand-waving.
5. **Record delivery constraints** the audience already imposes: target medium
   (Markdown repo, slide deck, print), static image vs. source block, light and
   dark backgrounds, language, and whether the diagram is current-state or
   proposed.
6. **Verify**: hand the one-paragraph brief (question + audience + decision +
   detail level + constraints) to a colleague; if they can pick a viewpoint
   without asking a question, the brief is complete.

## Intent mapping

Common phrasings and the purpose they imply:

| Request phrasing | Probable intent | Detail level |
|---|---|---|
| "explain the system to a new hire" | onboarding | context + container |
| "review my design" | critique | the level the design proposes |
| "document the architecture" | reference | full viewpoint set |
| "why is this slow / failing" | incident reasoning | runtime + failure paths |
| "what will this cost to change" | scoping | container + dependency views |

If two intents fit, ask once which decision the diagram must unblock; do not
draw for both.

## Rules
- Never select a tool, notation, or renderer in this skill — that is
  `arch-tooling-selection` and `arch-viewpoints`.
- Never draw "everything about the system"; a diagram without a question has no
  acceptance test (see `arch-acceptance-criteria`).
- Prefer the coarsest level that supports the decision; detail can be added in a
  follow-up view (see `arch-large-diagrams`).
- Record unstated assumptions as assumptions, not facts; they are audited later
  by `arch-review-assumptions`.

## Done when
- A one-sentence architectural question exists and names the reader's takeaway.
- Every audience is listed with its decision and vocabulary constraints.
- The detail level is fixed and justified by the decision.
- Delivery constraints (medium, format, current vs proposed) are recorded.
- A fresh session could choose a viewpoint from the brief alone without asking
  any question.
