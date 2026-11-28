---
name: arch-composite-and-object-diagrams
description: Use when a classifier's internal parts, ports, and connectors, or a snapshot of instances and links at a moment, are required. Covers composite structure and object/instance notation and choosing a tool that supports it rather than approximating silently. Not for class-level design (see arch-class-diagrams), tool notation support checks (see arch-plantuml).
---

# Create Composite Structure and Object Diagrams

## Scope
In: either (a) the internal structure of one classifier — parts, ports,
connectors — or (b) concrete instances and links at a defined moment.
Out (see other skills): class-level design → `arch-class-diagrams`; component
contracts → `arch-component-interface-diagrams`; tool capability verification →
`arch-plantuml`, `arch-umlet-authoring`.

## Workflow
1. **Pick the diagram kind.** Composite structure answers "how is this
   classifier wired inside"; object diagrams answer "what exists right now".
   Never blend: an object diagram with class boxes, or a composite view with
   instance underlines, is a notation error.
2. **For composite structure:**
   - draw the classifier border (the part-of whole);
   - add *parts* (`partName : PartType`) — roles the classifier plays;
   - add *ports* on the border — typed interaction points;
   - add *connectors* joining parts, parts to ports, or ports to parts;
   - label each connector's assembly context when interfaces differ.
3. **For object diagrams:** list instances as `name : Class` underlined,
   attribute values at the snapshot moment, and *links* (instance-to-instance
   associations) with multiplicities only where they clarify. State the moment:
   "after checkout, before payment".
4. **Verify tool support before drawing.** Composite structure notation is the
   least-supported UML diagram in free tools; check PlantUML composite support
   or UMLet/diagrams.net manual drawing (see `arch-plantuml`,
   `arch-umlet-authoring`). If no available tool renders it, say so and choose
   the closest honest approximation with a legend — never silently approximate.
5. **Keep identity consistent.** Part types are the class names from
   `arch-class-diagrams`; instance names match logs or fixtures when the
   snapshot came from a real run (see `arch-evidence-model`).
6. **Verify**: every connector endpoint exists (part or port); every object
   diagram instance has a class that exists in the class view (see
   `arch-validate-cross-view`).

## Composite skeleton (PlantUML-style)

```text
@startuml
[OrderService] as svc
rectangle "OrderService" {
  port in
  port out
  part repo : OrderRepository
  part tax : TaxCalculator
  in -down-> repo
  repo -right-> tax
  tax -up-> out
}
@enduml
```

## Rules
- Never silently approximate composite structure with a box-and-line sketch;
  the approximation must be declared in the legend (see
  `arch-acceptance-criteria`).
- Never put behavior (sequences, state machines) inside a composite view;
  interactions belong to `arch-sequence-diagrams`.
- Never invent instance names in an object diagram when the snapshot is from a
  real run; use the real identifiers (see `arch-evidence-model`).
- Never mix class boxes and object boxes in one diagram without distinct,
  legended styling.

## Done when
- The diagram is purely composite structure or purely object/instance.
- Every part has a type, every connector has two real endpoints.
- Object diagram states the snapshot moment and shows attribute values that
  matter to the question.
- Tool support was verified, or the declared approximation is legended.
