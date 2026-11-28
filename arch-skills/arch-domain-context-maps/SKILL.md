---
name: arch-domain-context-maps
description: Use when showing bounded contexts, ownership, and upstream/downstream relationships. Covers context maps, integration boundaries, and keeping domain boundaries distinct from deployment boundaries. Not for deployment topology (see arch-cloud-topology-views), service call detail (see arch-service-api-views).
---

# Create Domain Boundary and Context Maps

## Scope
In: the business subdomains and bounded contexts of a system or organization,
with their integration relationships and team ownership.
Out (see other skills): where things run → `arch-cloud-topology-views`,
`arch-uml-deployment-views`; per-service API semantics →
`arch-service-api-views`; system-level portfolio →
`arch-c4-landscape-context`.

## Workflow
1. **List bounded contexts, not services.** A bounded context is a language
   boundary: "Ordering", "Fulfillment", "Billing". Evidence: model namespaces,
   team charters, ubiquitous-language clashes (an "Order" in two contexts with
   different meanings proves two contexts) (see `arch-evidence-model`).
2. **Assign ownership.** Every context has exactly one accountable team.
   Ownership is shown by grouping contexts under team boundaries — a context
   with two owners is a modeling error to flag, not to draw twice.
3. **Classify each relationship** using a consistent relationship vocabulary:
   - `U → D` upstream/downstream (supplier/consumer),
   - `anti-corruption layer` marker where the consumer translates,
   - shared model / partnership where both change together.
   Pick one notation family and legend it; do not mix DDD arrow styles.
4. **Draw integration boundaries as context edges only.** The edge says "these
   contexts integrate", with mechanism if known (events, sync API). Detailed
   endpoints and payloads are out of scope (see `arch-service-api-views`).
5. **Keep domain boundaries independent of deployment boxes.** One deployable
   hosting two contexts is normal; draw the deployable as an annotation on the
   contexts, never as a boundary that swallows them (deployment owners:
   `arch-uml-deployment-views`, `arch-cloud-topology-views`).
6. **Verify**: for each context, its domain language should be internally
   consistent; for each edge, the relationship type must be stated — an
   unlabeled edge hides an upstream dependency nobody budgeted for.

## Relationship legend template

| Mark | Meaning |
|---|---|
| `A ⇒ B` | A is upstream of B (B depends on A's model) |
| `A --ACL--> B` | B isolates itself with an anti-corruption layer |
| `A ⇄ B` | partnership / shared model, changes coordinated |
| dashed edge | proposed integration, not yet built |

## Rules
- Never use a deployment unit, repo, or microservice as a bounded context
  without evidence they coincide (see `arch-evidence-model`).
- Never draw a context without an owner; "unknown owner" is a finding to
  surface, labeled as such.
- Never mix relationship vocabularies (U/D arrows plus informal "uses") in one
  map; legend one vocabulary only.
- Never let the map grow past ~12 contexts in one view; split by domain area
  (see `arch-large-diagrams`).

## Done when
- Every context has a name, owner, and evidence for its boundary.
- Every inter-context edge carries a relationship type from the legend.
- Deployment hosting is annotated, not drawn as a domain boundary.
- A reader can answer "who must we talk to to change X" from the map alone.
