---
name: web-frontend-practices
description: Use when deciding how much client-side technology a web UI needs or reviewing a page for baseline quality. Covers HTML-first semantics, progressive enhancement, hypermedia-vs-SPA-vs-vanilla-JS decision rules, accessibility baseline, asset budget. Not for htmx attribute mechanics (see web-htmx), template engine choice (see web-templating), CSS architecture (see web-styling), bundler and CDN setup (see web-build-and-delivery).
---

# Frontend Practices

## Scope
In: technology-tier decisions (server-rendered hypermedia vs SPA vs sprinkled JS), HTML semantics, progressive-enhancement policy, accessibility floor, JS/CSS asset budget.
Out (see other skills): htmx mechanics → web-htmx; client-side state patterns → web-alpine-js; rendering and template engines → web-templating; CSS organization → web-styling; build and delivery → web-build-and-delivery; security headers → web-frontend-security.

## Workflow
1. **Ask what the page must do without JavaScript.** If the core workflow (browse, search, create, edit) is form-and-link shaped, server-rendered hypermedia is the default and JS is an enhancement layer.
2. **Pick the interactivity tier** (table below) and record the choice in the project README so later sessions don't re-litigate it.
3. **Write semantic HTML first:** real `<a>`/`<button>`/`<form>` elements, one `<h1>`, landmarks (`nav`, `main`), a label on every input. A `<div>` with a click handler invented from scratch is a bug, not a shortcut.
4. **Enhance incrementally.** Each enhancement must fail safely: without JS the feature degrades to a full-page round-trip, never to a dead control.
5. **Enforce the asset budget.** Default is no framework and no build step; every added KB or library needs a named requirement recorded in the README.
6. **Verify**: keyboard-only pass (Tab/Enter/Escape reaches and operates everything), landmarks and labels check, and a JS-disabled pass of the core workflow.

## Interactivity tiers
| Tier | When | Tooling |
|---|---|---|
| 1. Plain server-rendered | static content, simple forms | templates only (web-templating) |
| 2. Hypermedia dynamic | partial updates, inline validation, live lists | htmx (web-htmx), SSE for push (web-realtime-updates) |
| 3. Client state islands | menus, modals, optimistic rows, transitions | Alpine on top of tier 2 (web-alpine-js) |
| 4. Application UI | offline-first, canvas/editor, heavy local state | SPA framework — justify per screen, keep the rest on tiers 1–3 |

## Progressive enhancement in practice
- A control that mutates data is a `<form>` with a real `action`, upgraded by htmx — not a click handler with no fallback.
- The server stays the source of truth for domain state; client state stays transient UI state (open/closed, draft input, focus).
- URLs stay shareable: any interesting view is reachable by GET.

## Accessibility baseline (floor, not goal)
- Every interactive element is focusable and keyboard-operable; a visible focus style is never removed without a replacement.
- Images carry alt text (or `alt=""` when decorative); icon-only buttons get `aria-label`.
- Dynamic content that users must hear is announced through a persistent live-region container (for example `role="status"`/implicit `aria-live="polite"`, or a deliberate `aria-live="assertive"` only for urgent interruption) that exists before the htmx update. Choose the politeness level and atomic behavior for the message, update its text rather than requiring assistive technology to infer that a swap occurred, and avoid making every visual swap a live region. htmx swap and indicator behavior does not create an accessible announcement automatically. Verify the flow with the supported screen readers/assistive technology and a keyboard-only pass.
- Body-text contrast ≥ 4.5:1; color is never the only signal.

## Anti-patterns (reject in review)
| Anti-pattern | Why it fails | Do instead |
|---|---|---|
| SPA for a CRUD app | pays framework cost, loses shareable URLs | tier 2 hypermedia (web-htmx) |
| `<div onclick>` as a button | unreachable, invisible without JS | `<button>` or `<a>`, enhanced after |
| Client fetch + render for data the server already has | duplicates state, breaks no-JS | server-render the fragment (web-templating) |
| Framework added "for later" | unused cost now, never removed later | add at the tier that needs it |
| `href="#"` + handler for navigation | dead link without JS | real `href`, upgraded by htmx |

## Recording the tier decision
```markdown
## Frontend strategy
Tier: 2 (hypermedia dynamic). Server-rendered templates + htmx; no build step.
Justification: form-and-link CRUD; partial updates for inline validation only.
Approved libraries: htmx (CDN). Anything else needs a README change here.
```

## Rules
- Never adopt tier 4 for a form-and-link workflow; exceeding the recorded tier requires a written justification.
- No new JS library or build step without a named requirement recorded in the README.
- Never ship a control that does nothing when JS fails; degrade to a form/link round-trip.
- The accessibility floor above is blocking, not advisory: keyboard operability, labels, and required live-region behavior ship with the feature.

## Done when
- The interactivity tier is recorded in the project README and every page complies.
- The core workflow passes the JS-disabled, keyboard-only, and landmark/label checks; required dynamic announcements are verified with assistive technology, not inferred from DOM attributes alone.
- JS payload matches the budget: no unexplained libraries, no build step unless justified.
