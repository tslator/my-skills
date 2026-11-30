---
name: arch-c4-component-views
description: Use when decomposing one C4 container into components. Covers component responsibilities, interfaces, dependencies, and preserving parent-view identities. Not for UML component notation (see arch-component-interface-diagrams), code-level package views (see arch-package-diagrams).
---

# Create C4 Component Views

## Scope
In: exactly one container from a container view (see
`arch-c4-container-views`); the output is the components that compose it and
their interfaces and dependencies.
Out (see other skills): UML component/interface notation →
`arch-component-interface-diagrams`; source-tree packages and import cycles →
`arch-package-diagrams`; class internals → `arch-class-diagrams`.

## Workflow
1. **One container per diagram.** A component view decomposes a single
   container; if you need two, you need two diagrams (see `arch-large-diagrams`).
2. **Restate the parent frame.** The diagram title names the container, and the
   incoming/outgoing edges from the container view are re-drawn as boundary
   context (external actor or container touching the boundary). Same names,
   same protocols (see `arch-validate-cross-view`).
3. **Derive components from responsibilities, not files.** A component is an
   cohesion cluster with an interface: "Order Intake", "Price Calculation",
   "Persistence Gateway". Evidence: module boundaries, entry points, package
   structure (see `arch-evidence-model`).
4. **Give each component a responsibility sentence and its interface** — the
   operations or events it offers. A component that cannot be phrased as
   "offers X to Y" is a grouping artifact, not a component.
5. **Draw dependencies toward the responsibility they use.** Arrow direction
   follows the caller/dependency convention used in the parent view; label
   with the interface or operation when it carries meaning.
6. **Verify**: replay one inbound edge from the container view through the
   components to an outbound edge; a request path that cannot be traced means a
   component or edge is missing.

## What a component view is not

| Mistake | Correct owner |
|---|---|
| Boxes are literally source folders | `arch-package-diagrams` |
| Boxes carry UML provided/required interface balls | `arch-component-interface-diagrams` |
| Boxes are classes with members listed | `arch-class-diagrams` |
| Boxes are deployables | `arch-c4-container-views` |

## Failure modes
- **Folder-shaped components:** boxes mirror `src/` directories. Re-cut by responsibility; the folder view belongs to `arch-package-diagrams`.
- **Dropped inbound edge:** a request path from the container view disappears during decomposition. The replay check in step 6 catches it.
- **Interface-free box:** a component with no operations or events is a grouping, not a component. Merge it into its caller or name what it offers.
- **Granularity mix:** one component is a module and its neighbor is a single class. Re-cut both at the same level.

## Rules
- Never decompose more than one container in a single component view.
- Never rename parent-view elements; identity continuity is the point of the
  C4 hierarchy (see `arch-validate-cross-view`).
- Never create a component with no interface; an unnamed responsibility is an
  assumption (see `arch-evidence-model`).
- Never mix granularity: if one box is a module and its sibling is a single
  class, re-cut the decomposition.

## Done when
- The diagram names exactly one parent container and re-draws its inbound and
  outbound edges with parent-view names.
- Every component has a responsibility sentence and a stated interface.
- Dependency arrows follow the parent view's direction convention.
- At least one end-to-end request path is traceable across the view.
