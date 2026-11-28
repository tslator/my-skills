---
name: arch-uml-deployment-views
description: Use when mapping software artifacts and execution environments onto UML nodes and devices. Covers communication path labels and distinguishing artifacts from running instances. Not for cloud-specific topology (see arch-cloud-topology-views), Kubernetes object views (see arch-kubernetes-views).
---

# Create UML Deployment Views

## Scope
In: deployable artifacts and the execution environments (nodes, devices) they
run on; the output is a UML deployment view with communication paths.
Out (see other skills): cloud provider topology → `arch-cloud-topology-views`;
Kubernetes objects → `arch-kubernetes-views`; C4 deployable semantics →
`arch-c4-container-views`; network segmentation → `arch-network-trust-zones`.

## Workflow
1. **Separate the three UML kinds and draw each correctly:**
   - *device* (stereotyped `<<device>>`): computational resource — server,
     phone, ECU, container host;
   - *execution environment* (`<<executionEnvironment>>`): runtime that hosts
     artifacts — JVM, browser, container image OS;
   - *artifact* (`<<artifact>>`): deployable file — jar, image, binary,
     script.
   Putting a jar "inside" a server without the runtime between them loses the
   execution-environment layer that causes real deployment bugs (see
   `arch-evidence-model`).
2. **Nest containment honestly.** Artifact runs in execution environment runs
   in device; nested node boxes encode this. A device with two runtimes gets
   two execution environments, not a merged box.
3. **Distinguish artifact from running instance.** The artifact is the file;
   the instance is `objectName : Artifact` deployed on a node. When instance
   count matters (3 replicas), draw instances or annotate `×3` — a single box
   hides scaling (see `arch-availability-recovery-views` for redundancy
   semantics).
4. **Label communication paths with protocol and medium.** Node-to-node links
   carry `<<protocol>>` labels (`HTTPS`, `gRPC over mTLS`, `CAN bus`);
   transport matters when environments differ (edge device on satellite link
   is not the same call as intra-region gRPC).
5. **Node attributes for decision-relevant properties**: OS, location,
   resource limits when they constrain the deployment. Omit trivia.
6. **Verify**: for each artifact, name the manifest or deploy script that
   places it (see `arch-evidence-model`); for each path, confirm the protocol
   from config — "probably HTTPS" is an assumption label.

## Notation template

```text
<<device>>  api-server-1
  <<executionEnvironment>> JVM 21
    <<artifact>> orders-api.jar  ×3
<<device>>  edge-gateway
  <<artifact>> router.bin
api-server-1 ──«HTTPS»── edge-gateway
```

## Rules
- Never use a cloud icon library where UML node semantics are required (see
  `arch-cloud-topology-views`); and never the reverse.
- Never draw an artifact on a node without its execution environment when the
  runtime is decision-relevant (JVM version, browser, firmware).
- Never leave instance counts implicit when replicas exist (see
  `arch-availability-recovery-views`).
- Never mix Kubernetes object granularity into a UML deployment view (see
  `arch-kubernetes-views`).

## Done when
- Every artifact sits in a stated execution environment on a stated device.
- Artifacts and running instances are distinguished where counts matter.
- Every communication path carries a protocol label backed by evidence.
- The view answers the deployment question posed (placement, runtime, or
  connectivity).
