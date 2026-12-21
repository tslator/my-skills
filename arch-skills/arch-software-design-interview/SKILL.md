---
name: arch-software-design-interview
description: "Use when a new application or feature needs its design captured before or during implementation. Covers a seven-section Software Design Document run as an interview: problem and domain, user experience, technical needs, testing and security gates, work plan, ripple effects, broader context. Not for producing diagrams (see arch-diagram-workflow), converting a PRD into an engineering brief (see meta-skill-eng-brief), choosing design patterns (see python-design-patterns)."
---

# Software Design Document Interview

Run the ArjanCodes Software Design Guide's seven sections as a guided
interview and produce a design document that lives with the code.

## Scope
In: interviewing section by section, writing `DESIGN-<feature>.md`, routing
follow-on work to owner skills.
Out (see other skills): diagram authoring → arch-diagram-workflow; domain
modeling process → arch-domain-driven-design; estimation detail →
arch-work-planning-estimation; rollout checklist detail →
arch-ripple-effects-rollout; pattern selection → python-design-patterns;
test implementation → python-unit-testing; security implementation →
python-application-security.

## Workflow
1. **Scope the interview**: new application or feature on an existing
   system? Infer from context; ask only if it cannot be inferred.
2. **Zoom-out round**: describe the whole software as broadly as possible,
   then zoom in: what is built first, what can be delayed, what is the
   low-hanging fruit, which build order lets you test soonest (MVP scoping).
3. **Section rounds**: one round per section below. Infer what the
   conversation and codebase already answer; ask the remaining questions in
   one batch per section, never one at a time.
4. **Write the document**: `DESIGN-<feature>.md` where the project keeps
   design docs (default `docs/design/`); every section present, even when
   the answer is "N/A — reason".
5. **Route follow-ons**: apply the owner skills from the Routing table for
   answers that imply concrete work; record deferred items in the document.
6. **Verify**: re-read the document against Done when; fill gaps before
   reporting.

## Interview sections
| # | Section | Questions to elicit |
|---|---------|---------------------|
| 1 | Define what you're building | What is it? Who is it for? What problem does it solve? How will it work? Which main concepts are involved and how do they relate? |
| 2 | Design the user experience | User stories as happy flows and alternative flows; impact on existing menus and navigation; wireframes or mockups where they clarify a flow |
| 3 | Understand the technical needs | New tables and fields; important algorithms or libraries; overall design, classes, and patterns; third-party software; specific edge cases to handle (e.g., a network connection error) |
| 4 | Implement testing and security | Coverage goals; which test kinds (unit, regression, end-to-end); side-effects on other areas; security checks required to ship; whether the feature needs a security audit |
| 5 | Plan the work | Time cost; steps and their durations; milestones and their order; migration scripts; main risk factors and fallback routes; Definition of Done |
| 6 | Identify ripple effects | Documentation to update; communication owed to existing users; external systems to update (payment provider, email marketing, sales) |
| 7 | Understand the broader context | Limitations of the current design; possible future extensions ("moonshots"); budget and other constraints |

## Routing
| Answer implies | Owner |
|----------------|-------|
| Bounded contexts, domain model, ubiquitous language | arch-domain-driven-design |
| Diagrams of classes, flows, data, or deployment | arch-diagram-workflow |
| Schema changes | arch-er-diagrams, python-orm-and-migrations |
| Class and pattern choices | python-design-patterns |
| Edge-case and error taxonomy | python-error-handling |
| Test strategy and coverage policy | python-unit-testing, python-integration-testing |
| Security gates and audit triggers | python-application-security |
| Estimation, milestones, Definition of Done | arch-work-planning-estimation |
| Docs, user communication, external-system rollout | arch-ripple-effects-rollout, python-documentation |

## Rules
- Never skip a section silently: every section is filled in or marked
  "N/A" with a reason.
- Design and implementation run in parallel: record the prototype decision —
  which crude prototype gets built to surface technical limitations.
- Problem before patterns: do not propose design patterns until section 1's
  concepts and relationships are written down.
- Distill the model: prefer removing concepts and scope over adding
  generality; record what was cut and why.
- Estimate risk-first: enumerate risk factors before totals; more risk
  factors means more time reserved for nasty surprises.
- Collect inputs once: never re-ask a question the conversation or codebase
  already answers.
- The document is the deliverable: do not implement the feature during the
  interview.

## Done when
- `DESIGN-<feature>.md` exists with all seven sections filled or marked
  "N/A" with a reason.
- The MVP scope and Definition of Done are stated, and deferred parts are
  named.
- Risk factors are listed with fallback routes and contingency time.
- Design limitations and moonshot extensions are recorded in section 7.
- Every routed owner skill is either applied or explicitly deferred in the
  document.
