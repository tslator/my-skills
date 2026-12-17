---
name: arch-layered-ports-adapters
description: Use when visualizing layers, hexagonal ports-and-adapters structure, or dependency direction. Covers ports, adapters, allowed versus observed dependencies and forbidding silent abstraction mixing. Not for C4 decomposition (see arch-c4-container-views), checking violations against code (see arch-validate-implementation-evidence), applying the pattern in code (see arch-ports-adapters).
---

# Create Layered and Ports-and-Adapters Views

## Scope
In: a system or container whose organizing idea is layering or hexagonal
architecture; the output shows layers/ports/adapters and the legal dependency
direction.
Out (see other skills): C4 deployable decomposition →
`arch-c4-container-views`; verifying claimed vs actual imports in code →
`arch-validate-implementation-evidence`; package-level cycle detection →
`arch-package-diagrams`; applying the pattern in code →
`arch-ports-adapters`.

## Workflow
1. **Pick the model the code actually uses.** Classic layers (UI → service →
   persistence) or hexagonal (domain core, ports, adapters). If the codebase
   mixes both, draw the dominant model and note the exceptions rather than
   inventing a third.
2. **Draw the core first.** Domain/core responsibilities in the center (or top
   of the stack). Everything else exists to serve it — the view must make that
   visible through position and arrow direction.
3. **Mark ports explicitly.** A port is an interface the core declares:
   driving ports (inbound: `PlaceOrderUseCase`) and driven ports (outbound:
   `OrderRepository`). Give each port its name from the code.
4. **Attach adapters to ports.** Each adapter implements or consumes exactly
   one port: REST controller → driving port; Postgres gateway → driven port;
   message consumer → driving port. Label the technology on the adapter, never
   on the port.
5. **Draw dependency arrows pointing inward.** In hexagonal views the arrow
   rule is non-negotiable: adapters depend on ports, the core depends on no
   adapter. Use the inward-arrow convention consistently and state it in the
   legend.
6. **Separate allowed from observed.** If the code violates the model (core
   importing an adapter), draw the violation as a distinct edge style labeled
   "violation" — the diagram documents intent and reality simultaneously (see
   `arch-validate-implementation-evidence` for systematic checking).
7. **Verify**: starting from any adapter, follow arrows inward; any path that
   reaches the core through another adapter, or any arrow pointing outward from
   the core, is a violation to label.

## Legend conventions

| Edge style | Meaning |
|---|---|
| solid → | allowed dependency (points inward) |
| dashed → | planned/proposed dependency |
| red/bold → | observed violation of the model |
| ball/socket | provided/required port pairing (when notation supports it) |

## Rules
- Never draw outward arrows from the core as if legal; violations get their own
  style and a label (see `arch-visual-conventions`).
- Never name ports after their technology (`PgRepository` is an adapter name,
  `OrderRepository` is a port name).
- Never mix C4 containers into a layer view; a "Persistence layer" box is a
  layer, a "orders-db" box is a container (see `arch-c4-container-views`).
- Never present observed violations as intended architecture; current vs
  proposed labeling is mandatory (see `arch-current-future-state`).

## Done when
- The view states which model (layered vs hexagonal) it depicts.
- Every port is named as the code names it, and every adapter maps to exactly
  one port.
- All dependency arrows point inward, or violations are styled and labeled.
- A fresh session can trace any inbound request from adapter through port to
  core without guessing.
