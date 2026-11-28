---
name: arch-hw-sw-allocation-views
description: Use when mapping software services, drivers, and firmware onto processors, cores, and devices. Covers keeping software responsibilities central in the view. Not for server deployment notation (see arch-uml-deployment-views), task scheduling detail (see arch-task-interrupt-views).
---

# Create Hardware/Software Allocation Views

## Scope
In: an embedded or distributed target — processors, cores, peripherals, and
buses — and the software (services, drivers, firmware, stacks) allocated to
them.
Out (see other skills): server/cloud deployment notation →
`arch-uml-deployment-views`, `arch-cloud-topology-views`; task priorities and
interrupt interaction → `arch-task-interrupt-views`; timing constraints →
`arch-timing-lifecycle-views`.

## Workflow
1. **Draw the hardware frame first**: ECUs/microcontrollers, cores, memory
   regions, peripherals (CAN controller, ADC, SPI devices), and the buses
   linking them (CAN, SPI, I²C, Ethernet). Source from schematics, datasheets,
   or board files — never from memory (see `arch-evidence-model`).
2. **Allocate software inside the hardware boxes**: each service, driver, or
   firmware module sits in the processor/core that executes it. The view's
   subject is *the allocation*, so software boxes carry responsibility names
   ("brake request arbitration"), not just file names — hardware readers and
   software readers must both find their layer (see `arch-viewpoints`).
3. **Show cross-allocation interfaces at the boundary**: where software
   crosses a hardware boundary (driver → peripheral, core-to-core IPC, DMA),
   draw the interface with its mechanism (`SPI DMA`, `shared-memory ring`,
   `mailbox`). Silent hardware access is a review finding.
4. **Mark memory placement when decision-relevant**: which allocations live in
   which memory (flash partitions, RAM regions, non-retained backup domain);
   a service moved into a shrinking partition is a real class of field bug.
5. **Annotate responsibility ownership**: which team owns each software box
   and each hardware block; allocation disputes live at these seams (see
   `arch-domain-context-maps` for the organizational analogue).
6. **Keep software central**: the diagram answers "where does this software
   run and what does it touch", not "what is the board design". Drop
   hardware detail (power, passives) that carries no software consequence
   (see `arch-large-diagrams`).
7. **Verify**: every software box names its executing core/processor; every
   peripheral access traces to a driver in the allocation; diff against the
   build configuration (linker scripts, device trees, HAL config) (see
   `arch-validate-implementation-evidence`).

## Notation template

| Element | Convention |
|---|---|
| processor/core | nested frame `MCU1 · Cortex-M7 core0` |
| software allocation | box inside core frame, responsibility label |
| bus/peripheral | frame or node on hardware edge |
| cross-boundary interface | labeled arrow `SPI DMA`, `IPC ring` |
| memory region | sub-frame with partition labels |

## Rules
- Never allocate software to "the device" when the core matters; on
  multi-core targets, core-level allocation is the whole point (see
  `arch-task-interrupt-views` for per-task detail).
- Never draw hardware without its datasheet/schematic source recorded (see
  `arch-evidence-model`).
- Never mix server deployment vocabulary (VMs, regions) into an embedded
  allocation (see `arch-uml-deployment-views`).
- Never let the board schematic swallow the software story; hardware detail
  earns its place only through a software consequence.

## Done when
- Every software element is allocated to a named processor/core.
- Cross-boundary interfaces show their mechanism at each hardware seam.
- Memory placement is shown where it constrains the design.
- The view answers the allocation question with software responsibilities
  central.
