# Engineering Brief — <project name>

<!-- DELETE AFTER COPYING. Copy this file to docs/eng-brief.md in the
     project — or docs/briefs/<prd-name>.md when the repo keeps multiple
     PRDs — and fill it in.
     Provenance tags: explicit | confirmed | assumed | open.
     Requirement and constraint IDs are permanent: never renumber, reuse,
     or delete one. Status values: active | parked | removed. -->

| Field | Value |
|---|---|
| prd-source | <path or URL of the PRD this brief was derived from> |
| brief-version | 1 |
| last-run | <YYYY-MM-DD> |
| run-mode | first |

<!-- run-mode is the derivation mode of the latest run: first (no prior
     brief) or delta (re-run against a changed PRD). An audit-fix run
     corrects the brief after a review without the PRD changing: bump
     brief-version, update last-run, and append a changelog entry, but
     leave run-mode at its previous value — the derivation mode did not
     change. -->

## 1. Problem statement

<Customer's own words, confirmed by read-back. No jargon.>

## 2. Requirements

<!-- A `confirmed` item must quote the customer's answer in Evidence and
     cite its RB-ID; a bare "read-back N" pointer is invalid. A capability
     term may not presuppose an unresolved section-4 decision; use — when
     no neutral term applies, and tag analogous requirements alike. -->

| ID | Statement | Provenance | Evidence | Capability terms | Status |
|---|---|---|---|---|---|
| R-001 | <one distinct need> | explicit | "<verbatim PRD quote>" | <term; term> | active |

## 3. Constraints

<!-- C-IDs follow the same permanence, delta, provenance, and evidence
     rules as R-IDs. A removed constraint remains in this table with
     status `removed`; never recycle C-IDs. -->

| ID | Statement | Provenance | Evidence | Status |
|---|---|---|---|---|
| C-001 | <non-functional need or customer-stated limit> | confirmed | "<read-back quote>" | active |

## 4. Technology decisions

Capability needs from section 2, with the product choice resolved or left
open. A decision stays `open` until the customer chooses.

<!-- Decision status values: open | confirmed | agent-default. confirmed
     only when the customer chose; agent-default = taxonomy-derived default
     awaiting sign-off. agent-default applies to section-4 decisions only,
     never to requirement provenance tags. Put the supporting read-back
     citation only in RB-ID: confirmed = exactly one RB-ID; other statuses
     = —. Rationale must not be used as a second citation location. -->

| Capability | Decision | Status | Rationale | RB-ID |
|---|---|---|---|---|
| <capability term> | <product, or "open (A / B)"> | open | <why undecided> | — |

## 5. Decision log

- <YYYY-MM-DD>: decided <X> over <Y> because <reason>. (R-###)

## 6. Changelog

### Run 1 — <YYYY-MM-DD> (first)

- new R-IDs: R-001
- new C-IDs: C-001
- unchanged R-IDs/C-IDs: —
- changed R-IDs/C-IDs: —
- removed R-IDs/C-IDs: —

## 7. Derivation-ready tasks

Proposals only. Beads are created only when the customer issues the
creation command.

| Task | R-IDs / C-IDs | Notes |
|---|---|---|
| <proposed work item> | R-001, C-001 | <scope hint, constraint gate, uncovered need flag> |

## 8. Capability vocabulary used

Terms drawn from the `Covers` clauses of the library taxonomies.

- <term> — <plain-language gloss>

## 9. Read-back log

Append-only audit trail: RB-IDs are stable, rows are never renumbered or
deleted, and every run appends. Outcome: agreed | deferred | redirected.

| RB-ID | Run | Date | Question asked | Customer answer | Outcome | IDs affected |
|---|---|---|---|---|---|---|
| RB-1 | 1 | <YYYY-MM-DD> | <question put to the customer> | <customer's words> | agreed | R-001 |
