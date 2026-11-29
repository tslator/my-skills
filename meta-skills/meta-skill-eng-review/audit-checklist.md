# Engineering Brief Audit Checklist

Normative spec: `meta-skill-eng-brief/SKILL.md` + `eng-brief-template.md`.
Run every check each audit; record pass | fail | N/A (with reason).
Severity: **blocking** (brief must not drive planning), **major** (fix before
derivation), **minor** (fix at next convenience).

## Pass A — Conformance (brief vs. template and rules)

| ID | Check | Severity | Rule cited |
|---|---|---|---|
| A1 | Every template section 1–9 present; header table fields (`prd-source`, `brief-version`, `last-run`, `run-mode`) filled | blocking | brief §Inputs; template header |
| A2 | No template instructional comments (`<!-- … -->`) left in the delivered brief | minor | brief step 7 |
| A3 | Every requirement/constraint has an ID, provenance tag, and evidence; IDs well-formed (`R-###`/`C-###`) and unique | blocking | brief §Done when (e) |
| A4 | Provenance tags ∈ {explicit, confirmed, assumed, open}; `agent-default` never appears in sections 2–3 | blocking | template §2–3 comment; brief §Provenance tags |
| A5 | Every `explicit` evidence is a verbatim PRD quote | major | brief step 2; §Provenance tags |
| A6 | Every confirmed requirement/constraint cites exactly one RB-ID that exists in section 9, quotes the customer's answer in Evidence, and the RB row lists its ID in "IDs affected" | blocking | brief §Rules (confirmed promotion); template §2–3 comments |
| A7 | No `assumed` survives in a delivered brief — each was promoted via read-back or parked `open` | blocking | brief step 5; §Done when |
| A8 | Section-4 statuses ∈ {open, confirmed, agent-default}; a `confirmed` row cites exactly one RB-ID in the RB-ID column, and no other column carries that citation | blocking | template §4 comment; brief §Done when |
| A9 | R-ID/C-ID permanence vs. the previous version: no renumbering, reuse, or deletion; removed requirements and constraints retain their ID with status `removed` | blocking | brief §Rules (permanent IDs); step 6 |
| A10 | Changelog matches the actual unchanged/new/changed/removed R-ID/C-ID diff between the previous version and this run | major | brief step 6; §Done when |
| A11 | Read-back log append-only: prior RB rows byte-stable, RB-IDs not reused, every run appends | major | template §9 |
| A12 | Existing audit report run sections and finding rows remain byte-stable; re-audit appends rather than rewriting; N/A only when no previous audit report exists | major | review step 6 |

## Pass B — Fidelity (independent re-derivation from the PRD)

Re-extract requirements from the PRD before rereading the brief's section 2;
then diff.

| ID | Check | Severity | Rule cited |
|---|---|---|---|
| B1 | Every PRD bullet maps to ≥1 requirement or cited supporting evidence | major | brief step 9 (a) |
| B2 | No silent ambiguity resolution — every ambiguous PRD item is `open` with its exact question attached, or has a read-back | blocking | brief step 2; §Rules |
| B3 | No capability term presupposes an unresolved section-4 decision (e.g., "client-side state" while storage is `open`); `—` where no neutral term applies | major | brief step 3; step 9 (d) |
| B4 | No unnamed technology product presented as a requirement; undecided products are `open (A / B)` with candidates | blocking | brief §Rules (unnamed products); step 3 |
| B5 | Problem statement is the customer's own words, jargon-free | minor | brief §Rules (customer's words) |
| B6 | Analogous requirements tagged alike (same treatment of the same kind of evidence) | minor | brief step 3 |
| B7 | Section 8 lists every capability term used, each glossed, drawn from taxonomy `Covers` clauses — no standalone vocabulary | minor | brief §Inputs (capability vocabulary) |

## Pass C — Derivability

| ID | Check | Severity | Rule cited |
|---|---|---|---|
| C1 | Every R-ID/C-ID appears in ≥1 derivation-ready task (or a task's constraint note) or is marked as needing no task with a reason | major | brief step 9 (b) |
| C2 | Derivation-ready tasks reference only existing R-IDs/C-IDs | blocking | brief §Done when |
| C3 | Every resolved discussion item whose outcome the release gate must reflect generates an "update PRD" task | major | brief step 9 (c) |
| C4 | Fresh-session test: a reader can derive plans and skill selections without re-asking any question the customer answered or explicitly deferred | major | brief §Done when (last bullet) |
