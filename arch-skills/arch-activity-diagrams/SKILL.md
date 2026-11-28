---
name: arch-activity-diagrams
description: Use when modeling control and object flow as UML activity diagrams or informal flowcharts. Covers decisions, guards, parallel branches, joins, and swimlanes, and distinguishing UML activity semantics from informal flowcharts. Not for Mermaid flowchart syntax (see arch-mermaid-flowcharts), state-based semantics (see arch-state-machine-diagrams).
---

# Create Activity Diagrams and Flowcharts

## Scope
In: a process or algorithm whose control flow (and optionally object flow)
must be modeled, formally (UML activity) or informally (flowchart).
Out (see other skills): Mermaid flowchart syntax → `arch-mermaid-flowcharts`;
event-driven lifecycle → `arch-state-machine-diagrams`; message ordering
between services → `arch-sequence-diagrams`.

## Workflow
1. **Declare formality up front.** UML activity semantics (initial node,
   guards, fork/join, swimlanes/partitions, object nodes) or informal flowchart
   (shapes mean what the legend says). The choice changes every symbol; state
   it in the caption (see `arch-visual-conventions`).
2. **For UML activity diagrams:**
   - start at the filled initial node, end at the activity-final node;
   - decisions (`[]` diamond) carry guard labels `[balance >= total]` on
     outgoing edges — every branch needs a guard and every decision needs a
     fallback path;
   - forks (`||`) split concurrent flows; every fork needs a matching join —
     unbalanced fork/join is a deadlock drawn on paper;
   - swimlanes name the responsible role/system per column; a step in the wrong
     lane is an ownership finding.
3. **Use object nodes for data handoff.** A rounded rectangle with the object
   class between steps shows what is produced/consumed (`Order` → validate →
   `ValidatedOrder`), which plain flowcharts cannot express.
4. **For informal flowcharts:** define the shape legend (process, decision,
   store, external) before drawing and keep one meaning per shape; label edges
   when direction alone is ambiguous (see `arch-mermaid-flowcharts` for
   Mermaid mechanics).
5. **Bound the scope.** One activity per diagram; sub-activities that need
   their own detail become linked child diagrams (see `arch-large-diagrams`).
6. **Verify**: every decision's guards are mutually exclusive and cover the
   failure case; every fork has its join; walking from initial to final without
   getting stuck proves basic well-formedness.

## UML vs informal decision table

| Need | Choice |
|---|---|
| Guards, fork/join correctness, swimlane ownership | UML activity |
| Quick explanation of a simple branch flow | informal flowchart |
| Tool lacks activity notation (Mermaid) | informal flowchart with legend, or `arch-plantuml` |
| Reactive, event-triggered lifecycle | `arch-state-machine-diagrams` |

## Rules
- Never mix UML activity symbols and informal shapes in one diagram; the
  reader cannot know which rules apply.
- Never draw a decision without guards on all outgoing edges, or without a
  path for "none of the above".
- Never leave a fork without its join, or join flows that forked at different
  points (see `arch-validate-notation-semantics`).
- Never let swimlane names drift from the roles used in sibling views (see
  `arch-validate-cross-view`).

## Done when
- Caption declares UML activity or informal flowchart.
- All decisions guarded, all forks joined, initial and final nodes present.
- Swimlanes (if used) name real roles and every step sits in the owning lane.
- Object flow (if relevant) shows produced/consumed objects, not just control.
