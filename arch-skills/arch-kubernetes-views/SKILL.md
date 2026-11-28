---
name: arch-kubernetes-views
description: Use when showing images, workloads, pods, services, ingress, namespaces, and configuration dependencies. Covers choosing and stating the abstraction level explicitly. Not for C4 container semantics (see arch-c4-container-views), cloud network topology (see arch-cloud-topology-views).
---

# Create Container and Kubernetes Views

## Scope
In: a containerized or Kubernetes-deployed system; the output shows the
chosen abstraction level of workloads, networking, and configuration.
Out (see other skills): C4 "container" (deployable-unit) semantics →
`arch-c4-container-views`; VPC/region placement → `arch-cloud-topology-views`;
UML artifacts → `arch-uml-deployment-views`; storage replication →
`arch-persistence-replication-views`.

## Workflow
1. **Declare the abstraction level in the caption — this is the skill's core
   rule.** Three levels, one per diagram:
   - *application level*: images and their relationships (build outputs,
     registries, sidecar pairing) — tool-agnostic containers;
   - *workload level*: Deployments/StatefulSets/DaemonSets, Services,
     Ingress, ConfigMaps/Secrets references, namespaces;
   - *runtime level*: pods, replicas, node placement — only when the question
     is scheduling or isolation.
   Mixing levels (a pod next to an Ingress next to a registry) is the standard
   unreadable cluster diagram (see `arch-viewpoints`).
2. **Derive objects from manifests, not memory.** Read the deployed manifests
   or `kubectl get deploy,svc,ing,cm -o yaml` at a pinned context; names,
   replica counts, and image tags come from there (see `arch-evidence-model`).
3. **Draw namespace boundaries as frames**; objects belong to exactly one.
   Cross-namespace references (Service DNS, ingress into another namespace)
   are labeled edges — they are the coupling worth seeing.
4. **Model traffic flow, not just objects**: Client → Ingress/Gateway →
   Service → pods, with the Service selector as the link semantics. Label
   service types (`ClusterIP`, `LoadBalancer`) when exposure matters.
5. **Show configuration dependencies**: which ConfigMaps/Secrets a workload
   consumes (names only, never values), and operators/CRs when a custom
   resource drives behavior. Secret *names* are safe; their contents never
   appear (see `arch-sensitive-data-overlays`).
6. **Verify**: every drawn object exists in the manifests with matching name
   and replica count; every traffic hop resolves via selector or ingress rule
   (see `arch-validate-implementation-evidence`).

## Level selection table

| Question | Level |
|---|---|
| "what images do we ship, what pairs with what" | application |
| "how is traffic routed, what config does what" | workload |
| "why is scheduling/pinning/isolation failing" | runtime |

## Rules
- Never state the level implicitly; the caption names it (see
  `arch-acceptance-criteria`).
- Never draw replica pods individually at workload level — `×N` on the
  workload box; individual pods only at runtime level.
- Never render Secret values, tokens, or registry credentials in any view
  (see `arch-sensitive-data-overlays`).
- Never confuse a C4 container with an OCI container in mixed sets; keep the
  vocabularies in separate views (see `arch-c4-container-views`).

## Done when
- Caption declares application, workload, or runtime level, and the whole
  view respects it.
- Every object traces to a manifest at a recorded context/commit.
- Traffic path resolves through real selectors/ingress rules.
- Config dependencies show names only; zero secret content.
