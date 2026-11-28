---
name: arch-network-trust-zones
description: Use when representing network segments, routing boundaries, entry points, gateways, and firewalls. Covers permitted communication paths without disclosing secrets. Not for threat annotations (see arch-threat-model-dfd), identity and token flows (see arch-identity-flows).
---

# Create Network and Trust-Zone Views

## Scope
In: the network segmentation of a system — segments/subnets, trust zones,
gateways, firewalls, load balancers, and the permitted paths between zones.
Out (see other skills): threat/attack-surface annotation →
`arch-threat-model-dfd`; authentication and token flows →
`arch-identity-flows`; cloud region/VPC placement →
`arch-cloud-topology-views`; service call semantics →
`arch-service-api-views`.

## Workflow
1. **Define zones by trust, not by subnet habit.** A zone groups hosts with
   the same compromise blast radius and access rights: `public`, `dmz`,
   `app-internal`, `data`, `management/ops`, `guest`. Name zones in the
   legend; "subnet-3" is not a trust concept (see `arch-visual-conventions`).
2. **Draw zone boundaries as frames and the choke points on them**: firewalls,
   gateways, load balancers, bastion hosts sit ON boundaries, not inside
   zones — their whole meaning is the crossing they control.
3. **Enumerate entry points explicitly**: internet-facing listeners, VPN
   concentrators, partner links, ops/bastion access. Every entry point gets a
   label stating who may use it (`public HTTPS 443`, `VPN: staff only`).
   Missing entry points are how reviews miss exposure (see
   `arch-evidence-model` — source from security-group/rule exports).
4. **Draw permitted cross-zone paths only**, labeled with the rule that
   allows them (`sg-app→db: 5432`, `LB→app: 8080`). Default-deny is the
   convention: an undrawn path is a blocked path — state that in the legend.
   Do not enumerate intra-zone chatter.
5. **Sanitize before sharing — hard rule.** No firewall rule IDs, no account
   numbers, no full CIDR inventories, no device hostnames that map to
   internal assets, no credentials. Use zone names and service roles; exact
   CIDRs only when the audience is the network team (see
   `arch-sensitive-data-overlays`).
6. **Verify**: pick a host and ask "what can reach it, through what, on which
   port?" — every answer must be a drawn path or the stated default-deny;
   spot-check two rules against the exported config (see
   `arch-validate-implementation-evidence`).

## Legend template

| Mark | Meaning |
|---|---|
| nested frames | zone-in-zone (e.g., data zone inside app zone) |
| box on boundary | firewall/gateway controlling crossings |
| labeled arrow | permitted path + rule (port/service) |
| ⛔ on boundary | explicit deny worth stating (e.g., data→public) |
| `default-deny` note | undrawn cross-zone paths are blocked |

## Rules
- Never draw a cross-zone path without the permitting rule; "probably open"
  is an assumption label pending verification (see `arch-evidence-model`).
- Never include secrets, rule IDs, or exhaustive CIDR tables in a shareable
  view (see `arch-sensitive-data-overlays`).
- Never mix application-level calls (service A calls service B) into a zone
  view (see `arch-service-api-views`); zones see crossings, not features.
- Never let a host appear in two zones without splitting it or declaring the
  dual-homed convention in the legend.

## Done when
- Every zone has a trust definition in the legend.
- All entry points are enumerated with their allowed audience.
- Cross-zone paths carry permitting-rule labels; default-deny is stated.
- The view is sanitized for its intended audience and diffed against rule
  exports for the paths shown.
