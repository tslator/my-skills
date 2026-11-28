---
name: arch-c4-plantuml
description: Use when generating C4 views with the C4-PlantUML macro library. Covers pinning and vendoring macro includes for offline rendering and consistent element styling. Not for C4 view semantics (see arch-c4-landscape-context, arch-c4-container-views, arch-c4-component-views), base PlantUML usage (see arch-plantuml).
---

# Author C4-PlantUML Architecture Views

## Scope
In: C4 views (system context, container, component) generated with the
C4-PlantUML macro library on top of PlantUML.
Out (see other skills): what belongs in each C4 level →
`arch-c4-landscape-context`, `arch-c4-container-views`,
`arch-c4-component-views`; base PlantUML mechanics → `arch-plantuml`;
gateway rendering → `arch-kroki-renderer`.

## Workflow
1. **Vendor and pin the macro library.** Clone C4-PlantUML (free/open-source)
   at a tagged release into `vendor/c4p/` and include by relative path:
   `!include <C4/C4_Container>`. Never rely on the bundled PlantUML copy —
   its embedded C4 stdlib lags the library and changes with PlantUML
   versions. Record the tag in the source header (see
   `arch-reproducible-rendering`, `arch-offline-rendering`).
2. **Use the level-appropriate macro set**: `C4_Context` for landscape/
   context, `C4_Container` for containers, `C4_Component` for components —
   one view per diagram (semantics per the notation skills).
3. **Define elements with the macros, not raw rectangles**: `System()`,
   `System_Ext()`, `Person()`, `Container()`, `Component()`, boundaries via
   `System_Boundary()` / `Container_Boundary()`. The macros encode the
   official shape/color semantics; hand-rolled boxes break the visual
   contract (see `arch-visual-conventions`).
4. **Stabilize identities.** Element aliases and display names must match the
   shared identity list across the view set — C4's value is the hierarchy,
   and a renamed container severs it (see `arch-validate-cross-view`).
5. **Style consistently via the library's theme knobs** (`ElementStyle`,
   `RelStyle`, `SystemBorderLayout`) and a project-level style include so all
   diagrams share colors and fonts; add a legend include for custom
   relations (see `arch-templates-style-libs`).
6. **Label relations with technology + purpose**: `Rel(customer, web, "uses",
   "HTTPS")` — the macro's description/technology arguments exist for the
   C4 relation contract; leaving them empty hides integration risk (see
   `arch-c4-container-views`).
7. **Verify**: render with the pinned PlantUML + vendored macros (see
   `arch-plantuml`); confirm boundaries nest correctly and every element
   name matches the identity list (see `arch-validate-cross-view`).

## Skeleton

```text
@startuml orders-container
!include ../vendor/c4p/C4_Container.puml
Person(customer, "Customer", "places orders")
System_Boundary(orders, "Orders System") {
  Container(api, "Orders API", "Go", "accepts orders")
  Container(db, "Orders DB", "PostgreSQL", "stores orders")
}
System_Ext(pay, "Payment Provider", "external charging")
Rel(customer, api, "places", "HTTPS")
Rel(api, db, "reads/writes", "SQL")
Rel(api, pay, "charges", "HTTPS/JSON")
SHOW_LEGEND()
@enduml
```

## Rules
- Never use the PlantUML-bundled C4 stdlib in committed source; vendor the
  tagged library (step 1).
- Never hand-draw C4 shapes with raw rectangles; macros or nothing (step 3).
- Never rename elements between views; identity continuity is the C4
  contract (see `arch-validate-cross-view`).
- Never let one diagram span two C4 levels (see `arch-c4-component-views`).

## Done when
- The C4-PlantUML tag and PlantUML version are recorded in the source header.
- All elements come from the macro library with description and technology
  filled where known.
- Boundaries nest per C4 rules and names match the identity list.
- Rendering works offline from vendored includes alone.
