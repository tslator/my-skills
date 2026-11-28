---
name: arch-identity-flows
description: Use when showing principals, identity providers, token exchanges, and policy enforcement. Covers credential boundaries and authorization decision points without exposing credentials. Not for data classification overlays (see arch-sensitive-data-overlays), network zones (see arch-network-trust-zones).
---

# Create Identity and Authorization Flows

## Scope
In: an authentication or authorization flow — login, SSO, OAuth/OIDC
handshakes, service-to-service identity, or policy enforcement paths.
Out (see other skills): data classification and encryption overlays →
`arch-sensitive-data-overlays`; network zone placement →
`arch-network-trust-zones`; wire-level protocol mechanics →
`arch-protocol-views`; business interaction detail →
`arch-sequence-diagrams`.

## Workflow
1. **Draw on a sequence skeleton** (see `arch-sequence-diagrams` for
   mechanics): lifelines are the principals and services — User Agent, Relying
   Party, Identity Provider, API Gateway, Policy Decision Point, backend.
2. **Label every hop with the credential in flight by type and audience**:
   `auth code`, `ID token (aud=webapp)`, `access token (aud=orders-api,
   scope=orders.read)`, `session cookie`. The token's audience and scope are
   the security content; "token" alone hides confused-deputy risks (see
   `arch-evidence-model` — read the actual config/spec).
3. **Mark credential boundaries**: where a secret crosses from one trust
   domain to another — browser↔server, server↔IdP (back channel), service↔
   token endpoint. Back-channel vs front-channel distinction matters (browser
   sees front-channel artifacts); label the channel on each edge.
4. **Show authorization decision points explicitly**: PEP (enforcement) and
   PDP (decision) as distinct boxes when the split exists; the checked
   predicate (`scope contains orders.read`, `role == admin`) labels the
   decision. A request reaching a resource with no visible decision point is
   the finding.
5. **Draw the failure paths**: expired token, invalid audience, insufficient
   scope, revoked session — each produces a distinct outcome (401 vs 403 vs
   redirect to login); these paths document real behavior (see
   `arch-review-assumptions` when unverified).
6. **Sanitize absolutely**: no token values, secrets, client secrets, key
   material, or user identifiers in the diagram — types and claims structure
   only (see `arch-sensitive-data-overlays`).
7. **Verify**: walk the flow against the spec (OIDC discovery doc, OAuth
   config) step by step; every token's audience/scope claims match
   configuration (see `arch-validate-implementation-evidence`).

## Edge label template

| Label | Meaning |
|---|---|
| `auth code →` | front-channel code, short-lived |
| `← ID token (aud=webapp)` | back-channel token with audience |
| `access token (scope=orders.read)` | scoped delegation |
| `[PEP] scope check` | enforcement point + predicate |
| `401 token expired` | failure path outcome |

## Rules
- Never render real or realistic-looking tokens, keys, or passwords; even
  example values get copied into production (see `arch-sensitive-data-overlays`).
- Never collapse IdP and backend into one box when the split is the point of
  the flow (SSO, federation).
- Never omit the audience of a token; audience mistakes are a top confused-
  deputy cause (see `arch-protocol-views` for wire-level detail if needed).
- Never present a proposed authz design as current without labeling it (see
  `arch-current-future-state`).

## Done when
- Every hop labels the credential type, audience, and channel (front/back).
- Authorization decision points and their predicates are drawn.
- Failure outcomes (401/403/redirect) are shown per decision point.
- Zero credential values appear anywhere in the artifact.
