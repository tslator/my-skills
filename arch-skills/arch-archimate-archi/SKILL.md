---
name: arch-archimate-archi
description: Use when creating ArchiMate application or technology views with the Archi tool. Covers reusable model elements and keeping views focused on software architecture concerns. Not for C4 views (see arch-c4-container-views), UML semantic validation (see arch-validate-notation-semantics).
---

# Create ArchiMate Views with Archi

## Scope
In: architecture views that benefit from ArchiMate's layered enterprise
model (application and technology layers, relationships like
realization/serving) authored in the open-source Archi tool.
Out (see other skills): C4 hierarchy views → `arch-c4-container-views` and
`arch-c4-component-views`; UML semantic validation → `arch-validate-notation-semantics`; tool choice
itself → `arch-tooling-selection`.

## Workflow
1. **Keep the model, not just the view.** Archi's value is a repository
   (`.archimate` file, XML) of model elements reused across views; create
   elements once in the model tree, then place them in views. Duplicating
   an element per view defeats the tool and breaks consistency (see
   `arch-validate-cross-view`).
2. **Stay in the layers the question needs.** For software architecture,
   the *application layer* (application component/service, application
   function, application collaboration) and *technology layer* (device,
   system software, artifact, node) carry the load; business and motivation
   layers only when the audience is enterprise-level (see `arch-viewpoints`).
3. **Use ArchiMate relationship semantics precisely**: `serving` (technology
   serves application), `realization` (component realizes function),
   `assignment`, `aggregation` vs `composition`, `flow` vs `access` vs
   `serving` on active structure. Archi enforces legal relationships per
   element type — when the tool refuses a relationship, that is a modeling
   signal, not an obstacle (see `arch-validate-notation-semantics`).
4. **One viewpoint per diagram**: application collaboration, application
   usage, technology/physical, implementation & deployment — declare which
   viewpoint the diagram claims (see `arch-viewpoints`); Archi labels
   viewpoint elements accordingly.
5. **Style via the tool's styling, consistently per layer** (ArchiMate's
   layer colors are conventional — keep them unless the legend overrides);
   every override gets a legend entry (see `arch-visual-conventions`).
6. **Export and version**: Archi exports SVG/PNG/PDF per view and can
   HTML-export the whole model for browsing; commit the `.archimate` model
   file as the source of truth (see `arch-diagram-source-control`).
7. **Verify**: every placed element is a reference to a shared model element
   (no per-view duplicates); relationships are ArchiMate-legal (the tool
   helps, review confirms); the view answers its stated concern without
   enterprise-layer drift (step 2).

## Element mapping aid

| Software concept | Typical ArchiMate element |
|---|---|
| deployable service | Application Service |
| internal module | Application Component |
| process/pod/host | Node, Device |
| runtime image | Artifact, System Software |
| API contract | Application Interface |
| infra serving apps | Technology Physical/Node + Serving |

## Rules
- Never duplicate model elements across views; one element, many views
  (step 1).
- Never mix C4 levels ("container") vocabulary into ArchiMate views; the
  models use different element grammars (see `arch-c4-container-views`).
- Never let views sprawl into business/strategy layers without the audience
  needing them (step 2, see `arch-large-diagrams`).
- Never present ArchiMate layer colors as project-specific meaning without
  a legend override (see `arch-visual-conventions`).

## Done when
- The `.archimate` model is committed and every view places shared elements.
- Relationships are ArchiMate-legal and semantically chosen.
- Each view declares its viewpoint and stays within the needed layers.
- Exports are current with the model and legended where styling deviates.
