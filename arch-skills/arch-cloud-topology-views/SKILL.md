---
name: arch-cloud-topology-views
description: Use when showing compute, storage, networking, regions, and availability boundaries. Covers generic symbols and appropriately licensed assets. Not for UML deployment notation (see arch-uml-deployment-views), network segmentation detail (see arch-network-trust-zones), icon license checks (see arch-asset-licensing).
---

# Create Cloud and On-Premises Topology Views

## Scope
In: infrastructure placement — compute, storage, networking, regions,
availability zones, and the boundaries between them.
Out (see other skills): UML node/artifact semantics →
`arch-uml-deployment-views`; firewalls and segment rules →
`arch-network-trust-zones`; Kubernetes objects → `arch-kubernetes-views`;
redundancy/failover semantics → `arch-availability-recovery-views`.

## Workflow
1. **Choose the symbol strategy and commit to it.**
   - *Generic symbols* (boxes, cylinders, group frames labeled VPC/region):
     portable, renderer-friendly, no licensing questions — the default for
     text-based tools (see `arch-mermaid-flowcharts`, `arch-d2`);
   - *Provider icon sets*: recognizable but check license and availability —
     many official cloud icon packs are restricted; use only appropriately
     licensed assets and record their source (see `arch-asset-licensing`).
   Never mix icon packs from different sources in one view.
2. **Draw containment boundaries first**: organization → region → availability
   zone → VPC/VNet → subnet. Boundaries carry the failure and compliance
   semantics; elements placed inside them inherit the guarantees. Only draw
   boundaries that matter to the question (see `arch-viewpoints`).
3. **Place resources with role labels, not just product names.** `orders-api
   (3× VM)` or `orders-db (managed PG, Multi-AZ)` — the reader needs the role
   and the mode, the product name is secondary (see `arch-evidence-model` for
   sourcing from IaC state).
4. **Draw cross-boundary paths deliberately.** Inter-region links, peering,
   VPN, and internet ingress are the expensive and risky edges; label them
   (`inter-region, encrypted`). Intra-zone chatter usually does not need
   drawing at topology level (see `arch-network-trust-zones` for path detail).
5. **Mark managed vs self-operated** — the distinction defines who patches,
   who scales, and where the failure responsibility lies; use fill style plus
   legend, not color alone (see `arch-accessible-diagrams`).
6. **Verify**: diff the resource list against IaC (terraform state, `aws ec2
   describe-*`, `gcloud compute instances list`) — drift between diagram and
   IaC is the finding (see `arch-validate-implementation-evidence`).

## Boundary conventions

| Frame | Meaning | Typical guarantee |
|---|---|---|
| region | geographic area | data residency boundary |
| AZ | isolated failure domain | redundancy unit |
| VPC/VNet | private network scope | segmentation unit (see `arch-network-trust-zones`) |
| edge/CDN | outside the boundary | internet-facing |

## Rules
- Never use restricted provider icon packs without a license check recorded
  (see `arch-asset-licensing`); generic symbols are always acceptable.
- Never draw a region or AZ boundary decoratively; every drawn boundary must
  carry a real guarantee relevant to the question.
- Never present topology as current without dating it — cloud inventory
  changes weekly (see `arch-current-future-state`).
- Never include secrets, account IDs, or IP ranges that should not travel in
  a document (see `arch-sensitive-data-overlays`).

## Done when
- One symbol strategy is used, and icon provenance is recorded when icons
  are used.
- Every drawn boundary carries a guarantee relevant to the question.
- Resources show role and mode; managed vs self-operated is legended.
- Cross-boundary paths are labeled, and the view is diffed against IaC.
