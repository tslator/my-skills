---
name: arch-c4-container-views
description: Use when decomposing a system into applications, services, and data stores. Covers responsibilities, communication paths, and distinguishing a C4 container from an operating-system container. Not for component-level decomposition (see arch-c4-component-views), Kubernetes runtime views (see arch-kubernetes-views), C4 macro syntax (see arch-c4-plantuml).
---

# Create C4 Container Views

## Scope
In: one system from a context view (see `arch-c4-landscape-context`); the
output is its containers — deployable/runnable units with responsibilities —
and the communication between them.
Out (see other skills): inside one container → `arch-c4-component-views`;
pods/deployments/ingress as deployed → `arch-kubernetes-views`; macro syntax →
`arch-c4-plantuml`; storage topology beyond this system →
`arch-persistence-replication-views`.

## Workflow
1. **State the container disambiguation in the caption.** A C4 *container* is a
   deployable unit or process — web app, service, daemon, database, queue —
   not a Docker/OCI container. When both senses appear in one project, write
   "C4 container" in the legend and reserve "OCI container" for
   `arch-kubernetes-views`.
2. **Enumerate containers from evidence.** Each gets: name, technology
   (only when it matters to the decision), responsibility sentence. Sources:
   deployable artifacts, process lists, service catalogs (see
   `arch-evidence-model`).
3. **Add data stores as containers.** A database, cache, or broker the system
   owns is a container with a responsibility ("holds order state"), not just a
   cylinder with a product name.
4. **Draw communication as labeled directed edges** with protocol/mechanism
   (`HTTP/JSON`, `gRPC`, `SQL`, `publishes to topic orders.*`). Synchronous vs
   asynchronous distinction matters — annotate it (see `arch-service-api-views`
   for deeper call semantics).
5. **Preserve parent identity.** The system boundary and external actors keep
   the exact names from the context view; new names here must not silently
   rename them (see `arch-validate-cross-view`).
6. **Verify**: every container is reachable from at least one actor path; any
   orphan container is either missing a relationship or does not belong (see
   `arch-evidence-model`).

## Granularity test

Choose container granularity by asking: *would deploying this unit separately,
or swapping its technology, change the picture?* If yes for two boxes, they
are two containers; if swapping would not change any edge, merge them.

## Failure modes
- **Sense confusion:** a reader takes "container" to mean a Docker image. The caption disambiguation in step 1 prevents this; omitting it is the common error.
- **Ownerless cache or queue:** a Redis or broker box appears with no responsibility sentence. Either it owns state or it is a transport detail to label on the edge.
- **Unlabeled edge:** an arrow carries no protocol, so sync and async risk is hidden. Every edge needs mechanism and sync/async annotation.
- **Orphan container:** a box has no path from any actor. It is either a missing relationship or evidence that the container does not belong.

## Rules
- Never mix Docker/pod granularity into a C4 container view; deployment detail
  belongs to `arch-kubernetes-views`.
- Never add components (classes/modules) "just for one box" — that is
  `arch-c4-component-views` and gets its own diagram.
- Never show a data store without stating what it owns; two stores with the
  same responsibility is a finding, not decoration.
- Never draw edges without mechanism; a bare arrow hides sync-vs-async risk.

## Done when
- Caption states C4-container meaning and the system in scope.
- Every container has a responsibility sentence and evidence location.
- All edges carry protocol/mechanism and sync/async annotation.
- Names match the parent context view exactly; divergences are logged for
  `arch-validate-cross-view`.
