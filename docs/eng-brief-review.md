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

## Run 1 — 2026-11-22 — `docs/briefs/todo_list.md`

Audited brief: `docs/briefs/todo_list.md`, `brief-version` 1, `last-run`
2026-11-22, `run-mode` first. PRD: `docs/prds/todo_list_prd.md`.
Spec revision: `meta-skill-eng-brief/SKILL.md` + `eng-brief-template.md`,
working tree at commit `25dcf76` (spec files last changed in `e1d2e74`).
First-run audit: no previous version of this brief exists (no git history;
header `brief-version` 1) → ID-permanence diff checks A9 and A10 are N/A.
Read-back log answers are the customer's structured-question selections,
verbatim option labels, and are treated as valid customer answers.

### Findings

| # | Check | Severity | Finding | Evidence | Rule cited | Suggested fix |
|---|---|---|---|---|---|---|
| F-11 | B1 | major | PRD §5 bullet "Each task has a title and exactly one status: Active or Completed." maps to no requirement and is cited nowhere in the brief. The task data model (title + exactly one of two statuses) has no requirement home; the task-model task's ID list (R-002–R-006, R-020, R-021) never cites it. | PRD §5 bullet 1; absent from brief §§2, 3, 7 (verbatim search confirms no occurrence). | brief step 9 (a) (every PRD bullet maps to ≥1 requirement or cited supporting evidence) | Add a requirement (next free ID, R-022) with the verbatim quote as evidence, or cite the bullet as supporting evidence under R-003/R-010 and reference it in the task-model task. |
| F-12 | B1 | minor | The general view-update rule is uncited: §6.1 "The new task appears immediately if it matches the selected filter." and §6.5 "Visible results update after any successful action that affects the selected view." No requirement statement or evidence quote covers the immediacy/general-refresh rule. | Both bullets absent verbatim from the brief. | brief step 9 (a) | Cite both bullets as supporting evidence under R-014/R-015 (or the new data-model requirement). B1's default severity is major; downgraded to minor because every concrete sub-case is covered (R-006 ordering, R-015 status-change visibility, R-016 removal from every filter, R-018 add-under-Completed, acceptance scenario 1 via the acceptance-suite task). |
| F-13 | B6 | minor | Analogous requirements tagged unlike. All four PRD §9 discussion items were resolved by customer read-backs (RB-1–RB-4), yet R-020/R-021 are tagged `confirmed` (citing RB-1/RB-2) while R-013 and R-016 are tagged `explicit` with PRD-only evidence, despite resting on the same kind of evidence (PRD proposal + customer read-back agreement). | R-013 provenance `explicit` vs. RB-4 ("Always start on 'All' (Recommended)", IDs affected R-013); R-016 provenance `explicit` vs. RB-3 ("Confirmation, as written (Recommended)", IDs affected R-016). | brief step 3 (tag analogous requirements alike); §Provenance tags | Re-tag R-013 and R-016 `confirmed`, quoting the RB-4/RB-3 answers in Evidence (PRD quotes may remain as supporting evidence), or record the tagging rationale in the decision log. Not an A6 violation: the `explicit` quotes are verbatim and the read-backs exist; this is a consistency defect. |

### Check results

| Check | Result | Check | Result | Check | Result |
|---|---|---|---|---|---|
| A1 | pass (§§1–9 present; header fields all filled) | A5 | pass (all 36 `explicit` evidence quotes verified verbatim against the PRD, incl. curly-apostrophe normalization) | B3 | pass (no §2 term presupposes the open framework decision; "data serialization" is product-neutral; storage tier is confirmed, not open) |
| A2 | pass (no `<!-- … -->` comments remain) | A6 | pass (R-020→RB-1, R-021→RB-2: rows exist, quotes match the log verbatim, IDs affected list the requirement) | B4 | pass (no product named as a requirement; undecided framework is `open (Flask / Django / FastAPI)`) |
| A3 | pass (R-001–R-021, C-001–C-003: well-formed, unique, each with tag + evidence) | A7 | pass (no `assumed` survives) | B5 | pass (§1 is the customer's RB-6 words, jargon-free) |
| A4 | pass (§2–3 tags ∈ {explicit, confirmed}; `agent-default` appears only as a §4 decision status) | A8 | pass (statuses ∈ {confirmed, agent-default, open}; confirmed rows cite RB-5 and RB-7) | B6 | fail (F-13) |
| A9 | N/A — first-run audit; no previous brief version to diff | A10 | N/A — first-run audit (changelog sanity-checked: all 24 IDs listed as new, none claimed changed/removed) | B7 | pass (all seven §8 terms glossed and traceable to taxonomy `Covers` clauses: python-application-security, python-data-serialization, web-frontend-practices, web-templating, python-behavior-driven-development, web-frontend-testing, web-build-and-delivery; no standalone vocabulary) |
| A11 | pass (first run: no prior rows to disturb; RB-1–RB-8 unique, monotonic, single run appended) | B1 | fail (F-11, F-12) | C1 | pass (every R-ID in ≥1 task; C-001/C-003 marked no-task with reasons; C-002 exercised by acceptance-suite and PRD-update tasks) |
| B2 | pass (all four PRD §9 discussion items resolved by read-backs RB-1–RB-4; no other ambiguity silently resolved) | C2 | pass (tasks reference only existing R-/C- IDs) | C3 | pass (all four resolved discussion items → "Update PRD to record agreed discussion-item outcomes" task, keyed R-013, R-016, R-020, R-021, per release gate C-002) |
| — | — | — | — | C4 | pass (fresh session can derive plans/skill selections: read-back log complete, framework deferral recorded as RB-8 `deferred`, no answered or deferred question needs re-asking) |

### Verdict: **fail**

0 blocking, 1 major (F-11), 2 minor (F-12, F-13). The brief is structurally
sound and the read-back trail is intact (no A6-class violations), but the
unmapped task data-model bullet (F-11) must be fixed before the brief drives
derivation. F-12/F-13 can ride along with that fix.

---

## Run 2 — 2026-11-22 (re-audit) — `docs/briefs/todo_list.md`

Audited brief: `docs/briefs/todo_list.md`, `brief-version` 2, `last-run`
2026-11-22, `run-mode` first (unchanged). PRD: `docs/prds/todo_list_prd.md`
(unchanged). Spec revision: same as Run 1 (`meta-skill-eng-brief/SKILL.md` +
`eng-brief-template.md`, working tree at `25dcf76`).

Re-audit scope per the skill's re-audit step: previously failed checks (B1,
B6) plus checks whose inputs the fixes touched (A3, A5, A10, A11, C1, C2;
B7 conditional). The v1→v2 diff was taken against the reviewer's Run 1
transcription of v1 (v1 was never committed to git); it shows exactly the
declared changes and nothing else: header version bump; evidence additions
to R-001, R-013, R-014, R-016; new R-022; Run 2 changelog entry; the
task-model task now lists R-022.

### Prior-finding disposition

| # | Check | Status | Basis |
|---|---|---|---|
| F-11 | B1 | resolved | New R-022 "Each task has a title and exactly one status, which is either Active or Completed." with verbatim evidence "Each task has a title and exactly one status: Active or Completed."; R-022 added to the task-model derivation task. |
| F-12 | B1 | resolved | "The new task appears immediately if it matches the selected filter." now cited under R-001; "Visible results update after any successful action that affects the selected view." now cited under R-014. Both verified verbatim against the PRD. |
| F-13 | B6 | resolved | R-013 and R-016 now carry their read-back citations in Evidence ("(RB-4 confirmed the default-All choice)", "(RB-3 confirmed confirmation over undo)"). The author kept them `explicit` rather than re-tagging `confirmed`; accepted because the tagging now follows a consistent, auditable rule: `explicit` where the PRD's committed sections state the requirement text (read-back cited as confirmation of the linked discussion item), `confirmed` where the read-back is the sole source (R-020/R-021). All four §9 resolutions now show their RB trail. |

### Findings

None. No new violations introduced by the fixes.

### Check results (re-run scope)

| Check | Result | Check | Result |
|---|---|---|---|
| A3 | pass (R-022 well-formed and unique; all 25 IDs unique, each with tag + evidence) | A11 | pass (section 9 byte-identical to Run 1; RB-1–RB-8 unchanged, none reused; no new RB rows needed — no new customer questions were asked) |
| A5 | pass (0 misses across all explicit evidence in v2, including the three new quotes in R-001, R-014, R-022) | B1 | pass (F-11, F-12 resolved; the previously unmapped §5, §6.1, and §6.5 bullets are now requirement-backed or cited) |
| A10 | pass (Run 2 changelog — new: R-022; changed: R-001, R-013, R-014, R-016; removed: — — matches the actual v1→v2 requirement diff exactly; the task-table edit adding R-022 is a derivation-list update, not a requirement change) | B6 | pass (F-13 resolved; see disposition above) |
| C1 | pass (R-022 appears in the "Task model with file-based persistence" task) | B7 | N/A (no capability term changed: R-022 uses `—`; section 8 untouched) |
| C2 | pass (all task-table references resolve to existing R-/C- IDs; no unknown references) | — | — |

Note (not a finding): the header `run-mode` still reads `first` while the
changelog records a Run 2 audit-fix. The template defines no other
`run-mode` value and the brief skill's delta mode is for PRD re-runs, so
this is consistent with the template as written; flagged only for awareness.

### Verdict: **pass**

0 blocking, 0 major, 0 minor remaining. All three Run 1 findings (F-11,
F-12, F-13) are resolved and the fixes introduced no new violations. The
brief may drive planning, skill selection, and task tracking.

---

## Author response — 2026-11-22

The Run 2 awareness note on `run-mode` has been addressed in the
normative spec itself (tracked and closed as bead `my-skills-l9m`).
`meta-skills/meta-skill-eng-brief/eng-brief-template.md` now carries a
header comment stating: "`run-mode` is the derivation mode of the
latest run: first (no prior brief) or delta (re-run against a changed
PRD). An audit-fix run corrects the brief after a review without the PRD
changing: bump brief-version, update last-run, and append a changelog
entry, but leave run-mode at its previous value — the derivation mode
did not change."

Under this clarified rule, `docs/briefs/todo_list.md` v2 (`run-mode:
first` with a Run 2 audit-fix changelog entry) is explicitly correct,
not merely consistent-by-omission. No brief edit is required.

