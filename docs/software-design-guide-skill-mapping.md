# Software Design Guide — Skill Extraction & Mapping

Source: `docs/Software_Design_Guide.pdf` (ArjanCodes, 13 pages). Reviewed 2026-12-07.

## Summary

The guide is a **7-step framework for writing a software design document** before (and
while) building an application or feature. Its core thesis: write your design down using a
fixed structure, do design and implementation *in parallel*, and spend more effort
understanding the problem than applying patterns. The seven sections:

1. **Define what you're building** — problem, audience, concepts and relationships. Heavily
   Domain-Driven Design flavored: build a crude prototype early, distill the model (delete
   concepts, "the best refactoring is removing code"), zoom out broadly then zoom in to
   scope an MVP and decide build order.
2. **Design the user experience** — user stories (happy + alternative flows), mockups,
   impact on existing navigation. Warning against over-generic solutions built without
   validating user need (the analytics-dashboard anecdote); UI changes carry hidden costs
   (docs, user communication, bugs).
3. **Understand the technical needs** — database changes, algorithms/libraries, classes and
   design patterns (UML/Mermaid for diagrams), third-party software, and explicit edge
   cases (e.g., network errors). Includes four concrete coding heuristics: prefer functions
   over classes; keep things small and simple; separate creating a thing from using it; use
   abstraction (ABCs/Protocols in Python, Traits in Rust).
4. **Implement testing and security measures** — coverage goals, test kinds, side-effects on
   other areas, security checks and audit triggers. Key ideas: the "tester's mindset" (design
   interfaces that nudge users into the happy flow and make invalid states unrepresentable —
   Enum instead of string), strict typing catches edge cases early, don't chase 100%
   coverage, write tests assuming the code will change, use a formatter (Black/Ruff).
5. **Plan the work** — estimates, milestones and order, migration scripts, risk factors with
   fallback routes, Definition of Done. Estimate risk first; more risk factors ⇒ reserve
   more time for surprises.
6. **Identify ripple effects** — documentation updates, user communication, external systems
   (payment provider, marketing, sales). The non-code work around a release is large and
   must be planned early.
7. **Understand the broader context** — record current design limitations (a starting point
   for future change), list "moonshot" extensions, note budget/other constraints.

Closing note: design patterns are deliberately deferred — understand the problem first;
patterns are the *second* phase.

**Overall fit with the library:** the Python *implementation* advice (functions over classes,
abstractions, Enums, formatters, coverage philosophy) maps cleanly onto existing
`python-*` skills as **enhancements**. The *process* material (design-doc framework, DDD
modeling, MVP scoping, estimation/risk, ripple effects) has **no owner** in the current
taxonomy — that is where new skills would go. The diagramming items are already well served
by `arch-skills`.

## Item → Skill Mapping

| # | Item from the guide | Guide § | Existing skill(s) | Disposition |
|---|---------------------|---------|-------------------|-------------|
| 1 | 7-section design-document framework (write a design doc even for small features; structured template trains design thinking) | all | — (closest: `meta-skill-eng-brief`, `python-documentation`) | **New skill**: software design brief / design-doc authoring (cross-language, arch- or meta-level) |
| 2 | Domain-Driven Design: domain model, crude prototype first, distilling the model, design and implementation in parallel | 1 | `arch-domain-context-maps` (diagrams only), `python-behavior-driven-development` (ubiquitous language) | **New skill**: domain-driven design process (strategic design, model distillation); enhance BDD with ubiquitous-language tie-in |
| 3 | Zoom out/zoom in scoping; MVP definition; build order to test sooner ("low-hanging fruit", delay parts) | 1 | — | **New skill candidate**: MVP scoping & incremental delivery (could fold into #1 or #12) |
| 4 | "The best refactoring is removing code"; simplify by deleting concepts | 1 | `python-code-organization`, `python-design-patterns` ("when not to use a pattern") | Enhance: deletion-as-refactoring guidance |
| 5 | User stories: happy + alternative flows; mockups/wireframes; impact on existing menu/navigation structure | 2 | `arch-use-case-diagrams` | **New skill candidate**: user-story & flow authoring (requirements level) |
| 6 | Validate user need before building; avoid over-generic solutions; UI changes carry hidden costs (docs, comms, bugs) | 2 | — (closest: `python-web-applications`, `python-desktop-applications`) | Enhance #1/#5 (scope-validation checklist); YAGNI framing |
| 7 | Data-model changes in design docs (new tables/fields) | 3 | `arch-er-diagrams`, `arch-physical-schema-diagrams`, `python-orm-and-migrations` | Covered; minor enhance: prompt for schema delta in design docs |
| 8 | Class design + design patterns in the design doc; UML/Mermaid (text-based, renders on GitHub/VS Code) | 3 | `arch-class-diagrams`, `arch-mermaid-design-diagrams`, `python-design-patterns` | Covered |
| 9 | Third-party software/library selection as an explicit design question | 3 | `python-dependency-management` | Enhance: selection/evaluation criteria, not just install/lock |
| 10 | Coding heuristics: functions over classes; keep modules/functions/classes small; separate creating a thing from using it (pass objects in); abstraction via ABCs/Protocols | 3 | `python-code-organization`, `python-design-patterns` (DI), `python-type-annotations` (Protocols), `python-language-practices` | Enhance: add these four heuristics explicitly (largest concrete enhancement cluster) |
| 11 | Document specific edge cases the system must handle (e.g., network error) at design time | 3 | `python-error-handling` | Enhance: design-time edge-case enumeration step |
| 12 | Test planning: coverage goals, test kinds (unit/regression/E2E), side-effects on other areas when adding a feature | 4 | `python-unit-testing`, `python-integration-testing` | Enhance: test-strategy section template; could also feed new-skill #1 |
| 13 | Security gates before shipping; feature's security impact; audit trigger | 4 | `python-application-security`, `arch-threat-model-dfd` | Enhance: pre-ship security checklist + "does this feature need an audit?" decision |
| 14 | Tester's mindset; design interfaces that nudge the happy flow; make invalid states unrepresentable (Enum vs string; strict typing catches edge cases) | 4 | `python-type-annotations`, `python-unit-testing`, `python-error-handling` | Enhance: "make illegal states unrepresentable" pattern with Enum/Literal examples |
| 15 | Settle on a coding standard + automatic formatter (Black/Ruff); "don't be fancy" | 4 | `python-code-quality` | Covered |
| 16 | Python loose typing vs Rust strictness trade-off; Python devs must anticipate usage | 4 | `python-type-annotations`, `python-language-practices` | Minor enhance: rationale content for gradual typing |
| 17 | Don't chase 100% coverage; write tests assuming change; assume code will be thrown away | 4 | `python-unit-testing` | Enhance: coverage philosophy / pragmatic-MVP testing stance |
| 18 | Work planning: estimates, milestones + order, migration scripts, risk factors + fallback routes, Definition of Done; risk-first estimating | 5 | — (closest: `python-orm-and-migrations` for migration scripts; `bd` for tracking) | **New skill candidate**: work planning & risk-first estimation |
| 19 | Ripple effects: docs to update, user communication, external systems (payment, marketing, sales) | 6 | `python-documentation` | **New skill candidate**: release ripple-effect checklist (or enhance `python-documentation` + `python-ci-cd` release flow) |
| 20 | Record design limitations + future extensions ("moonshots") + budget/other constraints in the design | 7 | `python-documentation` (ADRs), `arch-review-assumptions` | Enhance: ADR/design-doc template with "limitations & extensions" section |
| 21 | Understand the problem before reaching for design patterns (patterns are phase two) | closing | `python-design-patterns` | Enhance: front-load "problem first" guidance (skill already has "when not to use") |

## Suggested new skills (shortlist)

Ranked by gap size and reuse across subjects:

1. **`arch-software-design-brief`** (or a new cross-subject `design-` area) — the 7-section
   design-document framework itself: items 1, 3, 6, 12, 20. Depends-on: `arch-diagram-purpose`,
   `python-documentation` (ADR format). This is the document's core artifact and nothing in the
   library owns "author a feature design document".
2. **`arch-domain-driven-design`** — item 2: domain modeling, ubiquitous language, model
   distillation, prototype-in-parallel. Complements `arch-domain-context-maps` (which only
   draws the resulting map) and `python-behavior-driven-development`.
3. **`arch-work-planning-estimation`** — item 18: risk-first estimation, milestones,
   Definition of Done, migration/rollout tasks. No existing owner.
4. **`arch-ripple-effects-rollout`** — item 19: non-code release checklist (docs, user comms,
   external systems). Could merge into #1 as a section if a slimmer library is preferred.
5. **User-story & flow authoring** (item 5) — only if not folded into #1; `arch-use-case-diagrams`
   already covers the diagram side.

## Suggested enhancements (no new skills)

- **`python-code-organization`** — add the four coding heuristics (item 10): functions over
  classes, small-and-simple, separate creation from use, ABC/Protocol abstraction.
- **`python-type-annotations`** — add "make invalid states unrepresentable" (Enum/Literal vs
  free strings) as a design technique that removes edge-case code and tests (item 14).
- **`python-unit-testing`** — add the pragmatic coverage stance (item 17) and tester's-mindset
  framing (design APIs that nudge the happy flow).
- **`python-error-handling`** — add design-time edge-case enumeration (item 11).
- **`python-application-security`** — add pre-ship security gate checklist and feature security
  impact/audit trigger (item 13).
- **`python-documentation`** — extend ADR guidance with design-doc sections for limitations,
  moonshots, and ripple effects (items 19–20).
- **`python-design-patterns`** — strengthen "understand the problem before patterns" framing
  (item 21).
- **`python-dependency-management`** — add third-party evaluation/selection criteria (item 9).
