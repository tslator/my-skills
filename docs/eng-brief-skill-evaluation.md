# Evaluation Report: `meta-skill-eng-brief` — Brief Generation Quality

**Date:** 2026-11-21
**Scope:** The three generated briefs in `docs/briefs/` assessed against their source PRDs in `docs/prds/`, measuring how well the `meta-skill-eng-brief` skill achieved its stated objective.
**Method:** Full line-by-line comparison of each brief against its PRD, verification of every quoted evidence string against PRD text, verification of every capability term against the `Covers` clauses in `web-skills/taxonomy.csv` and `python-skills/taxonomy.csv`, and a template-completeness check against `meta-skills/meta-skill-eng-brief/eng-brief-template.md`.

---

## 1. The skill's objective (evaluation criteria)

The skill promises a PRD → engineering-brief bridge that is **derivation-ready**: a fresh session can plan work and select skills without re-asking the customer. Its testable claims:

| # | Claim | How tested |
|---|---|---|
| E1 | Every distinct PRD need becomes a requirement with a permanent ID, provenance tag, and verbatim evidence | Coverage sweep of each PRD section → brief |
| E2 | Ambiguities are never silently resolved; PRD open questions are interviewed or parked | Check each PRD "open/discussion" item against brief §2/§3/§4 |
| E3 | Capability is separated from technology; unnamed products stay `open` with candidates | Inspect §4 of each brief |
| E4 | Capability vocabulary is derived from taxonomy `Covers` clauses only | Grep every term against both taxonomy CSVs |
| E5 | Changelog, decision log, and derivation-ready task list are internally consistent | Cross-reference IDs and counts |
| E6 | Template contract honored (location, sections, fields) | Diff against template |

---

## 2. Per-brief assessment

### 2.1 `todo_list_brief.md` ← `todo_list_prd.md` — **Strong**

- **Coverage (E1): excellent.** All ten PRD sections map cleanly: §3 included → R-001–R-006, §5 → R-007–R-013, §6.1–6.5 → R-014–R-036, §7 → R-037–R-042, §3 excluded → R-043, §10 → C-002. Spot-checked quotes are verbatim. The 13 acceptance scenarios are correctly treated as evidence/traceability rather than duplicate requirements, and the task list's "13 scenarios" count is correct.
- **Open items (E2): excellent.** All four §9 discussion items were resolved through claimed read-backs and tagged `confirmed` with the read-back cited (R-044 persistence, R-045 title cap, R-029 confirm-vs-undo, R-046 filter memory), plus the product-type question (R-047). The decision log records each choice with rationale and ID.
- **Capability/technology separation (E3): excellent.** Persistence was confirmed as a *need* while the storage mechanism stays `open (browser localStorage / server-side database)` — exactly the skill's discipline. Interactivity tier and E2E runner also left open with taxonomy-named candidates.
- **Vocabulary (E4): clean.** All eight terms (HTML-first semantics, progressive enhancement, accessibility baseline, client-side state, responsive design, Playwright flows, accessibility audits, no-build-first default) verify against taxonomy `Covers` clauses. The brief additionally flags an honest **uncovered need** (browser persistence storage has no taxonomy owner) — a genuinely useful signal beyond the template.
- **Weaknesses.**
  - Read-back evidence is a bare pointer ("read-back 2") with no quoted customer answer, unlike the contact-directory brief. The audit trail for the five `confirmed` items is thin and unverifiable from the artifact alone.
  - A few capability-term stretches: R-017 (add-under-Completed feedback) tagged `accessibility baseline` is a feedback-behavior requirement more than an a11y one.
  - At 47 requirements for a small app the extraction is very fine-grained; defensible under "one requirement per distinct need," but it makes the derivation task list carry large ID ranges.

### 2.2 `timer-stopwatch-eng-brief.md` ← `timer_stopwatch_prd.md` — **Strong**

- **Coverage (E1): excellent.** A 164-line PRD maps to 65 requirements + 4 constraints with no gaps found: §5 → R-013–R-019, §6.1 → R-020–R-025, §6.2 → R-026–R-031, §6.3 → R-031–R-038, §7 → R-039–R-048, §8 → R-049–R-051 + C-002, §9 → R-052–R-057, §10 → R-058–R-061, §13 → C-004. Scenario count (14) correct.
- **Open items (E2): excellent.** All six §12 open product decisions resolved (§12.1→R-062, §12.2→R-057, §12.3→R-063, §12.4→R-064, §12.5→R-065, §12.6→C-003), each in the decision log. Notably good judgment: the PRD labels §3 scope as "proposed product decisions, not externally established requirements," and the brief correctly tagged R-007–R-012 `confirmed` (read-back 7) rather than `explicit`.
- **Capability/technology separation (E3): excellent.** Timing source (monotonic clock), Notification API vs in-page fallback, preference storage, and E2E runner all left `open` with candidates and rationale tied to requirement IDs.
- **Vocabulary (E4): mostly clean, some mislabels.** All terms exist in the taxonomies, but `responsive design` is used loosely for discoverability (R-016), duration visibility (R-024), display expansion (R-042), and lap auto-scroll (R-046) — only R-060 genuinely concerns viewport adaptation. Uncovered needs (background timing guarantees, notification permission flows, browser storage) are flagged honestly.
- **Weaknesses.**
  - `prd-source` records an external path (`/home/tim/projects/PRDs/…`) although the PRD exists in-repo at `docs/prds/timer_stopwatch_prd.md` — a traceability defect.
  - C-003 is tagged `confirmed` yet contains an agent-supplied approximation ("≈ within 1 s over an hour"); a confirmed constraint should carry the customer's exact agreed number.
  - Same thin "read-back N" pointer problem as the todo brief.

### 2.3 `contact_directory_brief.md` ← `contact_directory_prd.md` — **Strong with one real gap**

- **Coverage (E1): very good, one omission.** All 32 CD-xx functional requirements map 1:1 to R-001–R-032 with the CD IDs cited — the best traceability of the three. §5 data model → R-033; §9 → C-006; all six §10 "Decisions Needed" items resolved (size→C-001, length limits→C-002, ordering→C-004, permanent deletion→C-003, scope→R-034/R-035). **Gap: the PRD §4 Excluded list (import/export, bulk operations, groups/tags/favorites, photos, custom fields, change history) is never captured as a requirement or constraint** — unlike the other two briefs, which each froze their exclusion list (todo R-043, timer R-012). A derived plan would lose that anti-scope-creep guard. The §3 assumption "users enter and maintain contact details themselves" is also unrecorded.
- **Open items (E2): best practice.** This is the only brief that **parks** an item honestly: C-005 (measurable usability targets) stays `open`/`parked` with the exact question attached, instead of inventing a number. It is also the only brief that quotes the read-backs verbatim ("What I hear you saying is: …" + "agreed"), giving a real audit trail for `confirmed` tags — exactly what the skill's read-back gate demands.
- **Capability/technology separation (E3): excellent.** Eight open decisions (framework, auth, storage, collation, search implementation, email validation, frontend tier, E2E runner), each with candidate options and a reason for remaining open.
- **Vocabulary (E4): the weakest point.** Several terms are **invented and falsely attributed** to taxonomy skills: `collation and sorting`, `search matching`, `empty-state design`, `confirmation dialog`, `navigation state`, `unsaved-changes guard`, and `persistence` do not appear in any `Covers` clause of the web or python taxonomies, yet §8 attributes them to `python-relational-database-access`, `python-language-practices`, `web-frontend-practices`, etc. `idempotency` is technically in `python-background-jobs`, but citing it for repeated-save safety is a stretch. This violates the skill's explicit rule ("derive terms from the Covers clauses … never author a standalone vocabulary"). Ironically, this brief's honest per-term slug attribution is what exposes the fabrication.
- **Minor:** the problem statement is a patchwork of ellipsed PRD quotes rather than clean customer language; the changelog omits the "resolved open decisions" line the other two briefs include (the decision log covers it).

---

## 3. Cross-cutting findings

**Honored well:**
- Template structure: all 8 sections present in all three briefs; header metadata (prd-source, version, last-run, run-mode) filled.
- Provenance discipline: no requirement is `assumed`-orphaned; every `confirmed` item cites a read-back; every `explicit` quote verified verbatim against the PRD (zero misquotes found across ~145 requirements).
- Technology neutrality: no brief names a product the customer didn't choose; §4 tables are the strongest part of all three artifacts.
- Derivation-ready lists: reference only existing IDs, add scope hints ("easy to get wrong" flags), acceptance-scenario hooks, and — in two briefs — uncovered-need flags. No beads were created, per the skill's stop rule.

**Systemic deviations:**
1. **Artifact contract broken on location and naming.** The skill specifies `docs/eng-brief.md` per project; the three files sit in `docs/briefs/` under three different naming conventions (`todo_list_brief`, `contact_directory_brief`, `timer-stopwatch-eng-brief`). One `prd-source` points outside the repo.
2. **Uneven read-back evidence standard.** Contact-directory quotes read-backs verbatim; todo and timer cite bare "read-back N" pointers. The skill should mandate the contact-directory standard, since `confirmed` without a quoted agreement is unverifiable in a fresh session — the exact scenario the "Done when" clause targets.
3. **Vocabulary derivation is not enforced.** Two briefs stayed within taxonomy terms; one fabricated ~7 terms with false slug attributions. Nothing in the verify step (step 9) currently checks vocabulary provenance.
4. **Template instruction comment retained** in all three briefs (cosmetic).
5. **Coverage breadth:** 3 of 14 available PRDs have briefs — fine as a pilot, but the exclusion-list inconsistency shows per-run behavior varies.

---

## 4. Scorecard

| Criterion | todo_list | timer_stopwatch | contact_directory |
|---|---|---|---|
| E1 PRD coverage & evidence accuracy | 9.5 | 9.5 | 8 (exclusion list missing) |
| E2 Open-item handling | 9 | 9.5 | 10 (parked C-005 correctly) |
| E3 Capability/technology separation | 9.5 | 9.5 | 9.5 |
| E4 Vocabulary derived from taxonomy | 9 | 7.5 (term mislabels) | 5 (invented terms) |
| E5 Internal consistency (log/changelog/tasks) | 9 | 9 | 8.5 |
| E6 Template & artifact contract | 7 | 6 (external prd-source) | 7 |
| Read-back audit trail | 6 | 6 | 9 |
| **Overall** | **8.4** | **8.4** | **8.1** |

**Verdict: the skill substantially achieved its objective.** All three briefs are genuinely derivation-ready — a fresh session could plan, select skills, and flag open decisions without re-asking the customer — and the hardest parts of the skill (verbatim evidence discipline, capability-vs-technology separation, refusing to choose products, honest uncovered-need flags) were executed well, including one case of correctly *declining* to resolve an ambiguity (contact C-005). The failures are at the edges the skill under-specifies: vocabulary provenance enforcement, read-back evidence format, and artifact location/naming.

---

## 5. Recommendations

**For the skill (`meta-skill-eng-brief`):**
1. Add to step 9 (Verify): *every capability term in §2/§8 must appear verbatim in a taxonomy `Covers` clause or be listed under "Uncovered needs."* This is the only rule actually violated in substance.
2. Require the read-back quote itself as evidence for `confirmed` (contact-directory style); ban bare "read-back N" pointers.
3. Make "PRD exclusion/out-of-scope list must be captured as a requirement or constraint" an explicit extraction rule — the contact-directory omission shows it is currently left to agent discretion.
4. Pin the artifact path/naming convention (or make it an explicit input) so `docs/eng-brief.md` vs `docs/briefs/<name>_brief.md` stops drifting; require `prd-source` to be a repo-relative path.
5. Instruct: strip the template's instruction comment when copying.

**For the existing briefs:**
- `contact_directory_brief.md`: add an R-036 for the PRD §4 exclusion list; correct or re-flag the seven non-taxonomy capability terms in §2/§8.
- `timer-stopwatch-eng-brief.md`: fix `prd-source` to `docs/prds/timer_stopwatch_prd.md`; tighten the `responsive design` tags (R-016, R-024, R-042, R-046); pin C-003's exact agreed tolerance.
- `todo_list_brief.md`: quote the five read-back answers inline for audit parity.
- Normalize filenames (e.g., all `<project>_brief.md`).
