# Plan — Improve `meta-skill-eng-brief`

Source: review of `docs/briefs/todo_list_brief.md` against `docs/prds/todo_list_prd.md` (2026-11-21).

Scope: changes to the two files in `meta-skills/meta-skill-eng-brief/` (`SKILL.md`,
`eng-brief-template.md`). The seven review improvements map onto concrete edits below.
Fixes to the generated brief itself are separate work, not covered here.

---

## Phase 1 — Provenance auditability

Fixes: `confirmed` tags citing only "read-back N" are unverifiable.

**`eng-brief-template.md`**
- Add a new section **`## 9. Read-back log`** (after §8): table of
  `RB-ID | Run | Date | Question asked | Customer answer (verbatim or close paraphrase) | Outcome (agreed | deferred | redirected) | IDs affected`.
  RB-IDs are stable; the log is **append-only across delta runs** — never renumber or delete rows.
  The Outcome column also carries §4 decision deferrals (see Phase 3).
- In §2's template comment, note: `confirmed` items must cite a row in the read-back log
  (e.g., "RB-2") *and* the evidence cell must contain the customer's words, not just a pointer.

**`SKILL.md`**
- Workflow step 5 (Read-back gate): require every read-back and its outcome to be recorded
  in §9 before any item is tagged `confirmed`.
- Provenance table: extend the `confirmed` row — "evidence must include the customer's
  answer text and a read-back-log reference."
- Rules: extend the "never promote assumed → confirmed" rule with "…and a `confirmed` tag
  without a read-back-log entry is invalid."

## Phase 2 — §4 technology-decision semantics

Fixes: taxonomy-derived defaults mislabeled `confirmed`; undecided defaults drift silently.

**`eng-brief-template.md`**
- §4 header comment: define allowed Status values `open | confirmed | agent-default`;
  `confirmed` only when the customer chose; `agent-default` for taxonomy-derived defaults
  awaiting sign-off.
- Explicit note: `agent-default` applies **only** to §4 decision status, never to
  requirement provenance tags (those stay `explicit | confirmed | assumed | open`).

**`SKILL.md`**
- Step 3: state that a taxonomy default (e.g., "HTML-first markup") is `agent-default`,
  never `confirmed`, and must be surfaced in an interview round before it can be promoted.
- Add to "Done when": every §4 row is `confirmed` or `agent-default` with a read-back
  reference, or explicitly parked `open` **with the customer's deferral recorded in the
  read-back log**.

## Phase 3 — Interview coverage of open decisions

Fixes: PRD §9 items were interviewed but open §4 decisions were never asked.

**`SKILL.md`**
- Step 4 (Interview): add explicit routing — "open items include every §4 decision still
  `open` after extraction; before emitting the brief, put each open §4 decision in an
  interview batch or record the customer's deferral in the read-back log
  (Outcome = `deferred`)."
- Resolve the "Done when" tension: replace "without re-asking the customer" with
  "without re-asking any question the customer has already answered or explicitly deferred."

## Phase 4 — Capability-terms usage rules

Fixes: `client-side state` tagged on ~20 requirements pre-commits an unresolved storage
decision; inconsistent `—` vs tag usage.

**`SKILL.md`**
- Step 3 (Separate capability from product): add a rule — a capability term may not
  presuppose an unresolved §4 decision (e.g., don't tag "client-side state" while storage
  location is open). Use `—` when no neutral term applies; apply terms consistently across
  analogous requirements.
- Step 9 (Verify): add a check — "no requirement carries a capability term that implies an
  open technology decision."

**`eng-brief-template.md`**
- §2 header comment: one-line version of the same rule.

## Phase 5 — Stronger verification checklist

Fixes: dropped PRD clause (§6.3 title preservation on status change), unmapped IDs
(R-035, R-036), missing PRD-update task for the release gate (C-002).

**`SKILL.md`** step 9 becomes an explicit checklist:
1. Every PRD bullet/section maps to ≥1 requirement — as its own requirement **or** as
   cited supporting evidence (narrative/scenario sections such as Goals or acceptance
   scenarios may map as evidence rather than spawning duplicate requirements).
2. Every requirement ID appears in ≥1 derivation-ready task, or is marked task-free
   (exclusions, meta-constraints).
3. Every resolved discussion item that must be reflected back into the PRD generates a
   derivation-ready "update PRD" task when the release gate requires it.
4. Existing checks (IDs/evidence/changelog/template sections) retained.

## Phase 6 — Template hygiene and path flexibility

Fixes: leftover "Copy this file…" comment in emitted briefs; brief written to
`docs/briefs/` instead of the prescribed `docs/eng-brief.md`.

**`SKILL.md`**
- Inputs section: brief path defaults to `docs/eng-brief.md`, but allow
  `docs/briefs/<prd-name>.md` when the repo keeps multiple PRDs (mirror the `docs/prds/`
  plural layout); record the chosen path in the header table.
- Step 1 (Ingest): define the search order for an existing brief — `docs/eng-brief.md`
  first, then `docs/briefs/*.md` — so delta mode finds briefs at the variant path.
- Emit step: strip the template's instructional HTML comment from the delivered brief.

**`eng-brief-template.md`**
- Move the copy/path guidance comment so it is clearly marked "delete after copying," and
  add the path-variant note.

## Phase 7 — Close the loop with the library

Keeps the uncovered-need flag working end to end.

**`SKILL.md`**
- After step 8: when an uncovered need is flagged, offer to file it as taxonomy feedback
  against `<subject>-skills/taxonomy.csv` — hand off to `meta-skill-library-admin`
  (routing pointer only; do not add it to `Depends-on`, per AGENTS.md conventions).
- The offer is **output text only**: no automatic writes and no beads created (the
  existing "never create beads" rule stands); the agent proposes the feedback, the
  customer decides.

## Phase 8 — Validate

- **Dry-run regression**: re-walk the todo-list PRD against the revised skill/template and
  confirm the original failure modes are blocked: §4 rows cannot be `confirmed` without a
  read-back; open §4 decisions force an interview or recorded deferral; `client-side
  state` tagging is rejected; R-035/R-036 and the PRD-update task are caught by the verify
  checklist.
- **Convention check**: revised `SKILL.md` stays within 60–120 lines (split into a
  `reference/` file if it overflows); description formula unchanged; cross-references by
  slug only. Run `python scripts/check_skills.py` (it enforces the line budget and
  taxonomy sync) and fix any reported drift.
- Track each phase as a bead (`bd`) during implementation.

---

## Bead decomposition

Tracked as epic `my-skills-tey` (one bead ≈ one file, one concern; dependencies via
`bd dep add`). Review refinements above are folded into the bead descriptions.

| Bead | Covers | Scope (one file unless noted) | Depends on |
|---|---|---|---|
| `tey.1` | P1 template | §9 read-back log (stable RB-IDs, append-only, Outcome column) + §2 confirmed-evidence comment | — |
| `tey.2` | P1 skill | Step 5 gate, provenance-table row, Rules bullet for logged-evidence `confirmed` | tey.1 |
| `tey.3` | P2 template | §4 status vocabulary `open/confirmed/agent-default` (§4-only note) | — |
| `tey.4` | P2 skill | Step 3 agent-default semantics + Done-when §4 line | tey.3 |
| `tey.5` | P3 | Step 4 interview routing for open §4 decisions; Done-when re-ask wording | tey.2, tey.4 |
| `tey.6` | P4 | Capability-term rules (SKILL.md step 3 + template §2 comment) | — |
| `tey.7` | P5 | Step 9 verify checklist rewrite (incl. evidence-mapping exception) | tey.2, tey.6 |
| `tey.8` | P6 | Path flexibility + ingest search order + comment stripping | — |
| `tey.9` | P7 | Uncovered-need → taxonomy feedback handoff (suggestion-only) | — |
| `tey.10` | P8a | Line-budget audit; split to `reference/` if >120 lines; run `check_skills.py` | tey.1–9 |
| `tey.11` | P8b | Dry-run regression against the todo-list PRD | tey.10 |

Parallelizable first wave: `tey.1`, `tey.3`, `tey.6`, `tey.8`, `tey.9` (all unblocked).

---

**Sequencing:** Phases 1–2 are prerequisites for Phase 3 (the read-back log and §4 status
vocabulary are what the interview routing writes into). Phases 4–7 are independent of each
other.
