# Plan: `web-skills` subject area (htmx + companions)

Status: approved 2026-11-18. Complete 2026-11-18: all eleven rows are `ready`
(`web-htmx` and `web-frontend-practices` shipped first; the remaining nine
skills were authored per `docs/web-skills-completion-plan.md`).

## Category decision

htmx does not fit `python-skills` (it is language-agnostic) and is too small to
own a subject area alone. New subject area: **`web-skills/`** with `web-` slug
prefixes, per README § Adding a new subject area.

Why `web-` rather than `frontend-`: htmx is *server-driven hypermedia* — its
companion concerns (template rendering, SSE/WebSocket endpoints, CSRF wiring)
are half server-side. `frontend-` would misleadingly exclude them.

## Validator constraints that shape the taxonomy

- Every slug reference in a `SKILL.md` and every `Depends-on` entry must
  resolve **within the same subject area** — `web-htmx` cannot point at
  `python-*` slugs. The area must own all of htmx's boundaries.
- "Not for" clauses must name the owning slug, so each htmx exclusion
  (templating, realtime, security, testing, client-side JS, styling, delivery)
  needs a companion row. `planned` rows satisfy references without a
  directory, so `web-htmx` can ship first and grow around it.

## Taxonomy (`web-skills/taxonomy.csv`)

| Classification | Skill | Slug | Status | Depends-on |
|---|---|---|---|---|
| Workflow orchestration | New web project bootstrap | web-new-project | ready | web-project-setup; web-frontend-practices |
| Core development | Project setup | web-project-setup | ready | web-build-and-delivery |
| Core development | Frontend practices | web-frontend-practices | ready | web-htmx; web-templating |
| Application interfaces | htmx hypermedia UI | web-htmx | ready | web-templating; web-realtime-updates |
| Application interfaces | Server-rendered templates | web-templating | ready | web-frontend-practices |
| Application interfaces | Alpine.js interactivity | web-alpine-js | ready | web-htmx |
| Application interfaces | Realtime browser updates | web-realtime-updates | ready | web-htmx |
| Application interfaces | CSS styling | web-styling | ready | web-frontend-practices |
| Operations and quality | Frontend security | web-frontend-security | ready | web-htmx |
| Operations and quality | Frontend testing | web-frontend-testing | ready | web-htmx |
| Operations and quality | Build and delivery | web-build-and-delivery | ready | web-project-setup |

## Companion rationale

Each companion owns exactly one of htmx's "Not for" boundaries:

- **web-frontend-practices** — hypermedia-first decision layer: HTML
  semantics, progressive enhancement, htmx-vs-SPA-vs-vanilla-JS rules,
  accessibility floor, asset budget.
- **web-templating** — server-side HTML fragment rendering (Jinja2/templ/
  handlebars/ERB), partial composition, escaping. htmx swaps *rendered
  fragments*; that contract lives here, not in web-htmx.
- **web-alpine-js** — client-only state (menus, modals, transitions,
  optimistic UI). Boundary for the pairing rule "server state via htmx,
  client state via Alpine".
- **web-realtime-updates** — browser-side SSE/WebSocket: htmx SSE/WebSocket
  extensions, reconnect, backpressure. Mirrors how
  `python-real-time-communication` sits beside `python-web-applications`.
- **web-frontend-security** — CSRF via `hx-headers`, XSS from swap targets
  and `hx-vals`, CSP, cookie flags, htmx security config.
- **web-frontend-testing** — Playwright flows over swaps, indicators, OOB
  updates, history; accessibility audits of swapped content.
- **web-build-and-delivery** — CDN vs npm vs vendored `htmx.min.js`, ES
  modules, cache busting, extension loading, no-build-first default.
- **web-styling** — CSS architecture, custom properties, layout, dark mode.
- **web-new-project / web-project-setup** — orchestrator + foundation pair
  mirroring `python-new-project` / `python-project-setup`, added once enough
  skills are ready.

## First-wave skill descriptions

- **web-htmx**: Use when building or modifying htmx-powered hypermedia UIs.
  Covers hx-get/post/put/delete and hx-boost, hx-target/hx-swap strategies,
  out-of-band swaps, hx-trigger and polling, hx-indicator and request states,
  HTMX-* request headers and 204/4xx response conventions, CSRF via
  hx-headers, SSE/WebSocket extensions. Not for server-side template
  rendering (see web-templating), client-only interactivity (see
  web-alpine-js), realtime transport design (see web-realtime-updates),
  swap-target XSS policy (see web-frontend-security).
- **web-frontend-practices**: Use when deciding how much client-side
  technology a web UI needs or reviewing a page for baseline quality. Covers
  HTML-first semantics, progressive enhancement, hypermedia-vs-SPA-vs-vanilla-
  JS decision rules, accessibility baseline, asset budget. Not for htmx
  attribute mechanics (see web-htmx), template engine choice (see
  web-templating), CSS architecture (see web-styling), bundler and CDN setup
  (see web-build-and-delivery).

## Implementation steps

1. `web-skills/taxonomy.csv` — 11 rows, full formula descriptions.
2. `web-skills/web-htmx/SKILL.md` and `web-skills/web-frontend-practices/SKILL.md`
   from `SKILL_TEMPLATE.md` (60–120 lines each).
3. README § Current subject areas — add `web-skills/` bullet.
4. `python3 scripts/check_skills.py` must pass; installer and `catalog`
   discover the new area automatically.
