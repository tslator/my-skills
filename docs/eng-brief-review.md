# Engineering Brief Review — Audit Report

Append-only. Each audit appends a run section; prior rows are never rewritten.
Reviewer: `meta-skill-eng-review`. Spec revision: `meta-skill-eng-brief`
SKILL.md + eng-brief-template.md as of 2026-11-21 (post auto-offer edit).

---

## Run 1 — 2026-11-21 — `docs/briefs/contact_directory_brief.md`

Audited brief: `brief-version` 1, `last-run` 2026-11-21, `run-mode` first.
PRD: `docs/prds/contact_directory_prd.md`. No prior brief version exists →
delta checks A9/A10-diff run against the changelog claim only.

### Findings

| # | Check | Severity | Finding | Evidence | Rule cited | Suggested fix |
|---|---|---|---|---|---|---|
| F-1 | A1 | blocking | Section 9 (Read-back log) is absent; the brief ends at section 8. | Brief has §§1–8 only; template requires §9. | template §9; brief §Done when (every template section present) | Append the read-back log with every Run 1 read-back: question, customer answer, outcome, IDs affected. |
| F-2 | A6 | blocking | Seven items are tagged `confirmed` (R-034, R-035, C-001, C-002, C-003, C-004) citing "Run 1 read-back, agreed" with no RB-ID and no log to cite. | e.g. R-034 evidence: "…(Run 1 read-back, agreed)" — no RB-ID. | brief §Rules: a `confirmed` tag without a read-back-log entry is invalid | Add RB rows for each read-back and cite the RB-IDs in each Evidence cell, quoting the customer's answer. |
| F-3 | A11 | blocking | Read-back log missing entirely, though the problem statement and six items reference Run 1 read-backs. | §1: "scope assumptions confirmed by read-back, Run 1." | template §9 (append-only audit trail) | Same as F-1. |
| F-4 | B2 | blocking | PRD §3 "Working Assumptions … require product confirmation" are treated as confirmed without an auditable read-back; confirmation claims cannot be verified. | PRD §3 preamble vs. brief §1 claim "confirmed by read-back, Run 1". | brief step 2 (never silently resolve ambiguity); §Provenance tags | Record the actual read-backs in §9 or re-tag the affected items `open`/`assumed` pending sign-off. |
| F-5 | B3 | major | Capability terms presuppose the `open` §4 frontend-interactivity decision: "server-side HTML rendering" (R-001, R-003, R-004, R-013) and "client-side state" (R-012) while the hypermedia-vs-SPA tier is `open`. | §4 row "Frontend interactivity tier … open". | brief step 3 (a capability term may not presuppose an unresolved section-4 decision) | Replace with neutral terms (e.g. "page rendering", "unsaved-changes guard") or `—` until the tier is chosen. |
| F-6 | C3 | major | PRD §10 decisions resolved in Run 1 (directory size → C-001, entry lengths → C-002, ordering → C-004, permanent deletion → C-003) generate no "update PRD" task; the PRD still lists them under "Decisions Needed". | §7 has no update-PRD task. | brief step 9 (c) | Add a derivation-ready task: update PRD §3/§10 to record the resolved decisions. |
| F-7 | C4 | major | Fresh-session test fails: a fresh session cannot verify any `confirmed` item or §4 deferral because the read-back log is missing. | Consequence of F-1/F-2. | brief §Done when (fresh session can derive without re-asking) | Resolved by F-1/F-2 fixes. |
| F-8 | A2 | minor | Template instructional comment block left in the delivered brief (lines 3–6). | `<!-- Copy this file to docs/eng-brief.md … -->` | brief step 7 (strip instructional comments) | Delete the comment block. |

### Check results

| Check | Result | Check | Result | Check | Result |
|---|---|---|---|---|---|
| A1 | fail (F-1) | A5 | pass¹ | B3 | fail (F-5) |
| A2 | fail (F-8) | A6 | fail (F-2) | B4 | pass |
| A3 | pass | A7 | pass | B5 | pass |
| A4 | pass | A8 | pass | B6 | pass |
| — | — | A9 | N/A (no prior version) | B7 | pass |
| — | — | A10 | pass (first run; changelog matches ID set) | C1 | pass² |
| — | — | A11 | fail (F-3) | C2 | pass |
| B1 | pass (CD-01…CD-32, §3, §5, §8, §10 all mapped) | — | — | C3 | fail (F-6) |
| B2 | fail (F-4) | — | — | C4 | fail (F-7) |

¹ R-033's evidence joins two PRD §5 passages with an ellipsis — acceptable
quotation practice, noted for strictness.
² C-001–C-004 appear in task Notes rather than the Requirement-IDs column;
accepted as cited cross-cutting constraints.

### Verdict: **fail**

4 blocking, 4 major, 1 minor. The brief must not drive planning until the
read-back log is restored (F-1/F-2/F-3/F-4) and F-5/F-6 are fixed. This
matches the violation class that motivated this reviewer: `confirmed`
promotions without an auditable read-back trail.

---

## Run 2 — 2026-11-21 — delta-mode fixture (`/tmp/opencode/delta-fixture/`)

Synthetic two-run fixture (no real brief has ≥2 runs yet): previous version
with R-001–R-003; current version replaces R-002's content with R-003's
text, drops R-003, adds R-004, and claims `changed: R-002; removed: —`.
Scope: A9/A11 delta checks only (fixture exercises ID permanence and
changelog reconciliation).

### Findings

| # | Check | Severity | Finding | Evidence | Rule cited | Suggested fix |
|---|---|---|---|---|---|---|
| F-9 | A9 | blocking | R-003 deleted and its content renumbered into R-002: ID reuse plus deletion. Removed requirements must keep their ID with status `removed`. | previous R-002 "beta" → current R-002 "gamma (renumbered)"; R-003 absent. | brief §Rules (IDs permanent: never renumber, reuse, or delete); step 6 | Restore R-002 "beta"; mark R-003 status `removed`; give the new content a fresh ID (R-004+). |
| F-10 | A10 | major | Changelog claims `removed: —` and `changed: R-002`; the actual diff is removed: R-003, changed: none (R-002's claim is itself the renumbering). | §6 vs. section-2 diff. | brief step 6; §Done when (changelog matches this run's diff) | Regenerate the changelog from the true previous→current diff. |

### Check results

| Check | Result |
|---|---|
| A9 | fail (F-9) |
| A10 | fail (F-10) |
| A11 | pass (fixture carries no read-back log rows to disturb) |

### Verdict: **fail** (delta checks correctly caught both seeded violations)

---
