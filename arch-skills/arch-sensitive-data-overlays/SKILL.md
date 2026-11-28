---
name: arch-sensitive-data-overlays
description: Use when annotating diagrams with security controls and data sensitivity. Covers classification labels, encryption boundaries, key-management dependencies, audit paths, and explicit legends. Not for identity and token flows (see arch-identity-flows), lineage chains (see arch-data-lineage-views).
---

# Create Sensitive-Data and Control Overlays

## Scope
In: an existing view (container, data-flow, topology, schema) to annotate
with data classification and security-control information.
Out (see other skills): authentication/authorization flows →
`arch-identity-flows`; provenance chains → `arch-data-lineage-views`; trust
zone layout → `arch-network-trust-zones`; threat enumeration →
`arch-threat-model-dfd`.

## Workflow
1. **Fix the classification vocabulary first** from the organization's policy
   (e.g., `public / internal / confidential / restricted`, or GDPR-style
   `PII / PHI / payment`). Use the real labels, not invented ones; where no
   policy exists, propose one and mark it proposed (see `arch-evidence-model`).
2. **Classify data at rest and in motion per node and edge**: a store gets its
   highest classification (`orders-db: confidential+PII`); an edge gets the
   classification of what it carries. Mixed-content edges take the highest
   class present — averaging hides risk.
3. **Draw encryption boundaries**: where data is encrypted (TLS from browser
   to LB, at-rest on the store, field-level for card numbers) and where it is
   *not* — the plaintext segments are the findings. Label each boundary with
   mechanism class (`TLS 1.3`, `AES-256 at rest`, `pgcrypto column`), not
   key material (see `arch-identity-flows` for credential hygiene).
4. **Show key-management dependencies**: which KMS/HSM/Vault each encryption
   boundary depends on, as a labeled dependency edge. A store encrypted "by
   KMS" with no drawn KMS node is an incomplete claim; note key rotation
   cadence only when documented.
5. **Draw audit paths**: which actions write to which audit log/siem, with
   what is recorded (`authz decisions`, `PII reads`). Audit edges are often
   invisible in functional views and this overlay is where they belong.
6. **Legend everything** — classification marks, control styles, and the
   overlay's own conventions; an overlay without a legend is decoration (see
   `arch-visual-conventions`). Keep the overlay separable: the base view must
   remain valid when the overlay is stripped (see `arch-large-diagrams`).
7. **Verify**: pick the highest-class dataset and confirm its full path —
   every store, edge, and cache it touches carries the class or a justified
   exception (see `arch-validate-implementation-evidence`).

## Overlay legend template

| Mark | Meaning |
|---|---|
| `[C]`/`[P]` badge on node | classification class (confidential, PII) |
| shielded segment | encrypted; label gives mechanism class |
| open segment | plaintext — finding |
| `→ KMS` dependency | key-management dependency edge |
| `audit: authz` dashed edge | audit event path |

## Rules
- Never write actual keys, key names that leak structure, or sample
  sensitive values into the overlay (see `arch-identity-flows` hygiene).
- Never classify a node "internal" because it is a server; classify the data
  it holds (see `arch-evidence-model` for where classes come from).
- Never let the overlay grow so dense the base view is unreadable; split
  overlays per concern (classification vs audit) when needed (see
  `arch-large-diagrams`).
- Never mark encryption without the mechanism class; "encrypted" is a claim,
  not evidence.

## Done when
- Every in-scope node and edge carries a classification from the stated
  vocabulary (or a justified exception).
- Encryption boundaries show mechanism class and plaintext segments are
  visible.
- Key-management dependencies and audit paths are drawn with a complete
  legend.
- The base view remains valid with the overlay removed.
