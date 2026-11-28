---
name: arch-service-api-views
description: Use when showing service responsibilities, API boundaries, protocols, and call direction. Covers synchronous versus asynchronous interaction labeling. Not for broker and topic topology (see arch-event-driven-views), transaction coordination (see arch-saga-views).
---

# Create Service and API Interaction Views

## Scope
In: a set of services with their API boundaries, responsibilities, and the
calls that cross those boundaries.
Out (see other skills): brokers, topics, and subscriptions →
`arch-event-driven-views`; multi-service transaction logic →
`arch-saga-views`; per-request message detail → `arch-sequence-diagrams`;
where services run → `arch-kubernetes-views`, `arch-cloud-topology-views`.

## Workflow
1. **Enumerate services with responsibility sentences.** One sentence each,
   from the evidence model (code repos, service catalogs, API registries);
   a service whose sentence needs "and also" is two services or a vague
   boundary (see `arch-evidence-model`).
2. **Draw API boundaries as the service border.** Each crossing edge is an API
   call: label with protocol and style (`REST/JSON`, `gRPC`, `GraphQL`),
   direction follows the caller. Name the endpoint or operation only when it
   carries meaning for the question (`POST /charges`, not every route).
3. **Label sync vs async on every edge.** Solid arrow = request/response
   (caller waits); labeled async arrow or note = fire-and-forget, callback, or
   webhook. The distinction drives latency and failure behavior; an unlabeled
   edge hides it (see `arch-visual-conventions`).
4. **Mark direction discipline.** A → B means A calls B. If both call each
   other, draw two edges — a bidirectional arrow hides a cyclic dependency
   worth flagging (see `arch-package-diagrams` for the compile-time analogue).
5. **Annotate versioning and ownership where relevant**: API version (`v2`),
   owning team, and whether the API is public, partner-facing, or internal —
   boundary type changes the review bar (see `arch-domain-context-maps`).
6. **Verify**: pick one user-visible feature and trace its call chain across
   the view; every hop must exist in code or gateway config (see
   `arch-validate-implementation-evidence`).

## Edge annotation template

| Edge label | Meaning |
|---|---|
| `REST/JSON →` | synchronous HTTP call |
| `gRPC →` | synchronous RPC |
| `webhook ⇢` | asynchronous callback |
| `v1 (deprecated)` | versioned boundary to flag |
| `assumed · verify` | call not yet traced to code |

## Rules
- Never draw a call edge without evidence of the call site, gateway route, or
  stated design (see `arch-evidence-model`).
- Never route events through this view; broker-mediated flows belong to
  `arch-event-driven-views` — a "calls" arrow to a queue is a category error.
- Never collapse several services into one box to reduce clutter without
  saying so; the boundary is the subject of the view (see `arch-large-diagrams`).
- Never mix deployment detail (pods, regions) into an interaction view (see
  `arch-kubernetes-views`).

## Done when
- Every service has a responsibility sentence and owner.
- Every crossing edge carries protocol, direction, and sync/async label.
- Cyclic call pairs are visible as two edges, not one double arrow.
- One end-to-end feature trace is walkable on the view with evidence cited.
