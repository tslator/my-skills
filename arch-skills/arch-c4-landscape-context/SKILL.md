---
name: arch-c4-landscape-context
description: Use when drawing C4 system landscape or system context views. Covers software systems, people, external dependencies, ownership, and system boundaries, and separating landscape scope from single-system context. Not for container or component decomposition (see arch-c4-container-views, arch-c4-component-views), C4 macro syntax (see arch-c4-plantuml).
---

# Create C4 System Landscape and Context Views

## Scope
In: the systems, people, and external dependencies relevant to the question
(from `arch-diagram-purpose` and `arch-evidence-model`).
Out (see other skills): decomposing one system → `arch-c4-container-views`;
syntax and macros → `arch-c4-plantuml` or `arch-mermaid-architecture`; bounded
context semantics → `arch-domain-context-maps`.

## Workflow
1. **Choose landscape or context — they answer different questions.**
   - *System landscape*: all systems an organization runs and how they relate;
     scope is the portfolio.
   - *System context*: one system in focus, its users and direct dependencies;
     scope is that system's boundary.
   Never blend the two: a context diagram with three "focus" systems is a
   landscape diagram (see `arch-viewpoints`).
2. **Enumerate people (actors) first.** Roles, not named individuals: "Support
   Agent", "API Consumer". One actor per distinct interaction pattern.
3. **Enumerate systems.** Each gets: name, type (`internal` vs `external`),
   one-sentence responsibility. External means "not ours to change" — a SaaS, a
   partner API, a legacy system another team owns.
4. **Draw boundaries as groups.** Corporate boundary, region, or product line —
   only boundaries that carry meaning for the question. Ownership is shown by
   grouping, not by color alone.
5. **Label every relationship with intent + protocol.** `Support Agent →(uses,
   web) Internal Portal`, `Billing →(charges, HTTPS/JSON) Stripe`. Direction
   follows the call or initiation, never layout convenience.
6. **Verify**: hide the title; a reader who knows the domain should still name
   which system is in focus (context) or confirm nothing is missing from the
   portfolio (landscape) (see `arch-acceptance-criteria`).

## Element conventions

| Element | Shape | Notes |
|---|---|---|
| Person | rounded figure | role + brief description |
| System (internal) | filled box | name + responsibility |
| System (external) | shaded/dashed box | who owns it |
| Boundary | enclosing group | labeled, no nesting deeper than needed |

## Rules
- Never place two focus systems in a context view; promote to landscape or
  split (see `arch-large-diagrams`).
- Never mark a system `external` because it is unfamiliar; mark it external only
  when ownership lies elsewhere (see `arch-evidence-model` for evidence).
- Never leave a relationship unlabeled; "uses" without a mechanism hides the
  integration risk.
- Never introduce containers or databases at this level — that is
  `arch-c4-container-views`.

## Done when
- The view declares landscape or context scope in its caption.
- Every person and system has a name, responsibility, and internal/external
  status backed by evidence.
- All relationships carry intent + protocol labels with correct direction.
- Boundaries encode ownership only, and the legend explains every visual
  convention used.
