# Plan: Complete `web-skills` (remaining nine skills)

Status: approved 2026-11-18. Ships all nine `planned` rows in
`web-skills/taxonomy.csv` as `ready` in one pass.

Context: `docs/web-skills-plan.md` approved the taxonomy and companion
boundaries; the taxonomy `Brief description` column already contains each
skill's final formula description. This plan is authoring + validation only —
no taxonomy redesign.

## Current state

- `web-skills/` ships two `ready` skills: `web-htmx`, `web-frontend-practices`.
- Nine rows remain `planned`: `web-new-project`, `web-project-setup`,
  `web-templating`, `web-alpine-js`, `web-realtime-updates`, `web-styling`,
  `web-frontend-security`, `web-frontend-testing`, `web-build-and-delivery`.
- `scripts/check_skills.py` enforces: frontmatter `name` = directory name,
  description formula, 60–120 lines, all slug cross-references resolve
  in-area, taxonomy/directories in sync. Its `ORCHESTRATORS` set lists only
  `python-new-project`, so `web-new-project` must be added there.

## Per-skill recipe (applies to every skill below)

1. Create `web-skills/<slug>/SKILL.md` from `SKILL_TEMPLATE.md`.
2. Frontmatter `description` copied verbatim from the taxonomy
   `Brief description` column (it already follows the formula).
3. 60–120 lines (orchestrator exempt); all cross-references by slug.
4. After authoring: `python3 scripts/check_skills.py` must pass; flip the
   row's `Status` planned → ready.

## Wave 1 — reference skills htmx already points at

| Slug | Content focus |
|---|---|
| web-templating | Engine choice table (Jinja2 / templ / handlebars / ERB), fragment-vs-full-page contract with htmx (`HX-Request` branching), escaping policy, template unit tests |
| web-styling | Custom properties, flex/grid layout, utility-vs-component CSS, dark mode, responsive rules |
| web-alpine-js | x-data scopes, x-show/x-if/x-model, transitions, the pairing rule: server state via htmx, client state via Alpine |

## Wave 2 — operations skills (build on wave 1)

| Slug | Content focus |
|---|---|
| web-realtime-updates | SSE-vs-WebSocket decision table, htmx sse/ws extensions, reconnect/heartbeat, polling as fallback |
| web-frontend-security | CSP, CSRF wiring via `hx-headers`, swap-target / `hx-vals` XSS review, cookie flags, security response headers |
| web-frontend-testing | Playwright flows asserting htmx swaps / indicators / OOB updates, axe accessibility audits, screenshot regression |

## Wave 3 — foundation pair (cross-reference each other; write as one unit)

| Slug | Content focus |
|---|---|
| web-build-and-delivery | No-build-first default, CDN vs npm vs vendored scripts, ES modules, cache busting/fingerprinting, htmx extension loading |
| web-project-setup | Directory layout, dev server and reload loop, environment separation; delegates asset mechanics to web-build-and-delivery |

## Wave 4 — orchestrator + bookkeeping

1. `web-new-project` — orchestration skeleton per template §Orchestration:
   workflow steps are "apply skill X" in dependency order (no inlined
   sub-skill content), a Profiles section (project type × depth) with stated
   defaults, and the rule that collected inputs are never re-asked.
2. `scripts/check_skills.py` — add `web-new-project` to the `ORCHESTRATORS`
   set.
3. Flip all nine rows planned → ready in `web-skills/taxonomy.csv`.
4. Update `docs/web-skills-plan.md` status line; refresh the README
   § Current subject areas bullet for `web-skills/`.

## Validation gate

- `python3 scripts/check_skills.py` exits 0.
- Every taxonomy row for `web-skills` has Status `ready` and a matching
  `SKILL.md`.
- Close all beads for this plan.
