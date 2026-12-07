---
name: arch-work-planning-estimation
description: Use when a designed feature must be broken into estimated, ordered work before implementation starts. Covers risk-first estimation, milestones and ordering, migration and rollout tasks, fallback routes, and a Definition of Done. Not for automating build and release pipelines (see python-ci-cd), interview scoping (see arch-software-design-interview).
---

# Work Planning and Risk-First Estimation

Estimate from risk, not from optimism: enumerate what could go wrong first,
then size the work around it. More risk factors means more contingency time,
not a bigger single number.

## Scope
In: turning an accepted design into an ordered, estimated work plan —
steps, milestones, migration and rollout tasks, risk register with fallback
routes, and a Definition of Done.
Out (see other skills): producing the design itself →
arch-software-design-interview; pipeline and release automation →
python-ci-cd; writing the migration scripts → python-orm-and-migrations;
non-code rollout detail → arch-ripple-effects-rollout.

## Workflow
1. **Risk first**: list the risk factors of the design — unfamiliar
   integrations, external app stores or review processes, data migrations,
   performance unknowns. For each, write the fallback route to take if it
   turns out infeasible.
2. **Break into steps**: each step must be independently verifiable ("done"
   means something observable, not "80% finished").
3. **Estimate per step**: give each step a best-guess and a worst-case.
   Steps touching a listed risk factor get the worst-case weighted in;
   total contingency scales with the number of risk factors.
4. **Order for early testing**: sequence steps so the riskiest unknown is
   exercised soonest and the thin end-to-end slice runs before polish.
   Ask: which step lets everything after it be tested quicker?
5. **Group into milestones**: each milestone ends at a demonstrable state;
   mark which milestones are absolutely required and which can slip.
6. **Add the non-obvious tasks**: migration scripts, feature-flag removal,
   data backfills, and rollout items (see arch-ripple-effects-rollout) are
   first-class steps with estimates, not afterthoughts.
7. **Write the Definition of Done**: the explicit line between "absolutely
   required" and "optionally later". Anything not in the Definition of
   Done is deferred by default.
8. **Verify**: re-read the plan — every risk has a fallback, every step has
   an estimate and a verifier, every migration is a named step.

## Risk-to-contingency rule of thumb
| Risk profile | Contingency |
|---|---|
| No unfamiliar tech, no external parties | +10–20% |
| One external integration or a data migration | +30–50% |
| Unfamiliar platform, app-store review, or perf unknowns | +50–100%, and prototype the risk before committing dates |

## Rules
- Never state a total estimate before the risk list exists.
- Every risk factor must have a written fallback route; "we'll figure it
  out" is not a route.
- Never omit migration, backfill, or flag-removal steps from the plan; if
  none are needed, state that explicitly.
- Milestones must end in demonstrable states, not in percentages.
- Defer by default: work outside the Definition of Done is scheduled later
  or not at all, never absorbed silently.

## Done when
- A risk list exists with a fallback route per risk.
- Every step has an estimate and an observable "done" check.
- Milestones are ordered so the riskiest unknown resolves earliest.
- Migration and rollout tasks appear as named, estimated steps.
- The Definition of Done separates required from deferred work.
