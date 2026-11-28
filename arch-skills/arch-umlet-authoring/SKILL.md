---
name: arch-umlet-authoring
description: Use when creating or editing UMLet sketches, palettes, and templates. Covers text-configured elements, explicit relationships, reviewing custom Java element code before compiling or executing it, and retaining native editable source. Not for UML semantics review (see arch-validate-notation-semantics), export automation (see arch-umlet-rendering).
---

# Author UMLet Diagrams and Maintain Palettes

## Scope
In: creating or editing `.uxf` UMLet diagrams, custom palette elements, and
element templates.
Out (see other skills): whether the UML is *semantically* right →
`arch-validate-notation-semantics`; exporting/batch rendering →
`arch-umlet-rendering`; notation choice → `arch-tooling-selection`.

## Workflow
1. **Work from the `.uxf` file, always.** UMLet's native format is XML text;
   keep it in version control as the source of truth and never treat exported
   images as the artifact (see `arch-diagram-source-control`). Save early,
   save often — UMLet crash-recovery is weak; keep `.uxf.bak` files until the
   session ends.
2. **Understand the element model.** Each element is a text block (the label)
   plus attributes in the XML: position, size, color, and — for custom
   elements — a `customjava` code section that *draws* the element. Text
   configuration means the visible label is plain text with `#` line breaks;
   relationships (arrows) are separate elements with endpoints attached to
   element ids.
3. **Make relationships explicit elements, never floating lines.** Attach
   every arrow to its source and target elements so moves keep the diagram
   intact; a detached line is a lie after the next edit. Set arrow style and
   label to match the notation the diagram claims (see `arch-visual-conventions`).
4. **Build palettes deliberately.** Custom elements live in `palettes/` as
   `.xml` files; create one palette per project convention set (services,
   stores, zones) so teams draw consistently (see `arch-templates-style-libs`).
   Keep element names matching the shared identity list (see
   `arch-validate-cross-view`).
5. **Security rule for custom Java elements: review before execute.** A
   `customjava` element compiles and runs arbitrary Java on your machine when
   the diagram opens. Before using any palette or element from outside your
   team: read the code section, reject anything touching files, network, or
   reflection, and open unknown diagrams on an isolated machine first. Treat
   shared `.uxf` files like shared scripts, not like images.
6. **Keep sketches honest.** UMLet draws whatever you draw — it enforces no
   UML rules; element fidelity (does the diamond really mean composition?)
   is reviewed by `arch-validate-notation-semantics`, not by the tool.
7. **Verify**: reopen the saved `.uxf` fresh; every arrow stays attached after
   moving elements; custom elements render identically on a clean install
   with only your palette present.

## Rules
- Never compile or open diagrams with unaudited `customjava` code on a
  work machine (step 5 is a hard rule).
- Never keep only exports: the `.uxf` is the deliverable (see
  `arch-diagram-source-control`).
- Never draw UML semantics the notation skill does not sanction (see
  `arch-validate-notation-semantics`).
- Never scatter ad-hoc colors; define palette-level styles so changes
  propagate (see `arch-visual-conventions`).

## Done when
- The `.uxf` source is saved, versioned, and reopens cleanly.
- All arrows are attached elements, styled per the legend.
- Custom palette elements are reviewed Java and documented in the palette.
- A fresh install with the project palette renders the diagram identically.
