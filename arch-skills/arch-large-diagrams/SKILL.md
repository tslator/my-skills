---
name: arch-large-diagrams
description: Use when a single diagram is too dense to read. Covers splitting into linked views, intentional filters, overview-to-detail navigation, and shared element identities. Not for choosing viewpoints up front (see arch-viewpoints), layout tuning within one view (see arch-layout-routing).
---

# Manage Large Diagrams with Progressive Detail

## Scope
In: one diagram that has outgrown readability (dozens of nodes, unreadable
labels, "zoom to use" artifacts) and must become a navigable set.
Out (see other skills): choosing the viewpoint set before drawing →
`arch-viewpoints`; untangling a still-single view → `arch-layout-routing`;
cross-view reconciliation after splitting → `arch-validate-cross-view`.

## Workflow
1. **Confirm it is a size problem, not a layout problem.** If reordering and
   direction fixes (see `arch-layout-routing`) restore readability, stop
   here. Rule of thumb: beyond ~15–20 primary nodes or 30 edges, splitting
   beats tuning.
2. **Split by a filter the reader would choose anyway.** Legitimate filters:
   by viewpoint (runtime vs deployment), by bounded context or feature, by
   environment (prod vs dev), by audience (ops view vs product view). Record
   each view's filter in its caption — "Orders domain, runtime view, prod
   only" — so coverage is auditable and readers pick the right view (see
   `arch-viewpoints`).
3. **Build the overview as the index.** One overview diagram keeps only
   boundary-level elements and links to detail views; every detail view
   re-draws its parent frame (the boundary it sits in) so the reader never
   loses position — overview → detail → back.
4. **Carry shared identities.** An element appearing in several views keeps
   one name everywhere (the identity table feeds
   `arch-validate-cross-view`); detail views may add internals, never
   rename parents (see `arch-c4-component-views` for the hierarchy
   discipline).
5. **Make navigation real in the medium**: in docs, hyperlink the overview
   elements to detail pages/anchors; in decks, fixed order with the overview
   repeated between sections; in source tools, `!include`/page structures
   (PlantUML `newpage`, multi-page draw.io) only when the viewer supports
   them (see `arch-diagram-docs-integration`).
6. **Prune per view.** Each detail view shows only what its filter needs;
   out-of-scope neighbors appear as grayed context nodes, not deleted —
   dangling edges teach where the boundary is (see `arch-physical-schema-diagrams`
   boundary-table convention).
7. **Verify**: the union of detail views covers what the original diagram
   claimed (diff element lists); each view reads standalone with its parent
   frame; the overview links resolve.

## Split decision table

| Content shape | Split axis |
|---|---|
| many services, few shared | by bounded context |
| one flow, many systems | by scenario/feature |
| mixed concerns | by viewpoint (runtime/deployment/data) |
| many environments | by environment filter |

## Rules
- Never split by drawing area ("left half / right half"); split by meaning
  (step 2).
- Never rename an element when it moves into a detail view (step 4).
- Never delete context elements; gray them (step 6).
- Never let the overview drift from the detail set; coverage diff each round
  (step 7).

## Done when
- Every view states its filter and shows its parent frame.
- Shared elements share names across all views (identity table updated).
- Overview links resolve and coverage diff is empty.
- Each view reads standalone at normal zoom.
