# Skill Dependency Closure Fix Plan

## Problem

A user reported that choosing any web frontend skill pulls in the whole
hypermedia chain: `web-frontend-practices` depends on `web-htmx` +
`web-templating`, and `web-htmx` depends on `web-realtime-updates` — so
htmx-specific guidance is force-enabled even for projects (e.g. a
serverless game) where it cannot apply.

Investigation showed the issue is systemic, not a one-off quirk:

1. **`Depends-on` is populated with routing references, not prerequisites.**
   The AGENTS.md description formula requires every skill to end with
   `Not for <Z> (see <skill-slug>)`, and those cross-references were copied
   into the taxonomy `Depends-on` column. "Not for" pointers are
   bidirectional by design, so the graph is full of cycles:
   - `web-frontend-practices ↔ web-templating`
   - `web-htmx ↔ web-realtime-updates`
   - `web-frontend-practices → web-htmx → web-templating → web-frontend-practices`
   - `web-project-setup ↔ web-build-and-delivery`

   Closure over cycles means `{web-frontend-practices, web-htmx,
   web-templating, web-realtime-updates}` form one blob: picking any one
   enables all four.

2. **The installer amplifies it.** `scripts/install_skills.py`
   (`dependency_closure`, ~lines 112–134) expands transitively along
   `Depends-on` **and** every `see <slug>` reference found in the taxonomy
   Brief description. Since the description formula guarantees several
   `see` refs per skill, the closure of any skill is essentially its whole
   connected cluster — even after fixing `Depends-on`, the `see`-ref
   expansion would reproduce the same blob.

3. **The admin skill codifies it.**
   `meta-skills/meta-skill-library-admin/SKILL.md` step 2 ("expand
   transitively along `Depends-on` until closed") and its "Done when"
   ("full `Depends-on` closure appears exactly once") make over-enabling a
   correctness criterion.

Root cause: the design conflates two different relations —
*"I need this skill to be useful"* (true prerequisite) vs.
*"don't come to me for that topic"* (routing pointer).

## Improvements

### A. Redefine `Depends-on` as true enablement prerequisites (core fix)

Only list a dependency when the parent skill is incomplete or misleading
without it. Under that test, almost nothing in `web-skills/` depends on
anything; the only legitimate entry is probably `web-new-project` (an
orchestrator that composes the others). No information is lost by
trimming: the `Not for … (see …)` clauses in descriptions and the
"Out (see other skills)" lines already carry routing. Audit every
`<subject>-skills/taxonomy.csv`, not just web-skills.

### B. Stop expanding closure over `see <slug>` refs in install_skills.py

Drop the `see`-ref expansion in `dependency_closure`, or demote it:
report `see`-ref neighbors as *"suggested, not enabled"* in the preview
diff so the user opts in explicitly. Keep transitive closure only for
`Depends-on`.

### C. (Optional) Split the column if both relations are needed

Add a `Requires` column (feeds closure) alongside `See-also`
(informational). Only do this if step A surfaces real cases needing both
relations; prefer A alone otherwise.

### D. Add a cycle check to scripts/check_skills.py

`Depends-on` must be a DAG; a 2-cycle is a near-certain sign a routing
ref leaked into a dependency. The current taxonomy has four cycles —
this check would have caught the problem at authoring time. (The checker
currently only validates that referenced slugs exist.)

### E. Update meta-skill-library-admin wording

Reword step 2 and "Done when" to "requested slugs + `Depends-on`
(prerequisite) closure". Add a rule: cross-referenced siblings are
offered as suggestions, never auto-enabled. Add an interview note: for a
serverless game with no browser UI, even `web-frontend-practices` is
likely the wrong skill — catch that before closure mechanics matter.

### F. Document the boundary in AGENTS.md

Add one sentence to the skill authoring conventions: *`Not for …
(see …)` references are routing pointers and must not be copied into
`Depends-on`.*

## Order of execution

1. **D** — the guard (cheap; prevents regressions while fixing).
2. **A + B** — the actual fix (taxonomy trim + closure change), landed
   together so closure stays correct at every commit.
3. **E** — align the admin skill with the new semantics.
4. **F** — codify the convention.
5. **C** — only if A reveals cases needing both relations.

## Beads

Tracked under epic `my-skills-*` created by this plan (see issue
references in the tracker; labels: `dep-closure-fix`).
