---
name: web-alpine-js
description: Use when adding small amounts of client-side state and behavior to server-rendered pages. Covers x-data scopes, x-show/x-if, x-model forms, transitions, and the htmx pairing rule (server state via htmx, client state via Alpine). Not for server round-trip state (see web-htmx), interactivity tier decisions (see web-frontend-practices).
---

# Alpine.js Interactivity

## Scope
In: Alpine directive usage (x-data, x-show, x-if, x-model, x-transition), client state-island design, the htmx/Alpine state boundary, transition polish for server-rendered pages.
Out (see other skills): server round-trips and fragment swaps → web-htmx; fragment rendering → web-templating; interactivity tier decisions and accessibility floor → web-frontend-practices; server push transport → web-realtime-updates; script loading and vendoring → web-build-and-delivery.

## Workflow
1. **Assign every piece of state an owner first** (table below). If the value must survive a reload, be shared between users, or is authoritative, it is server state and belongs to htmx (web-htmx) — do not mirror it in Alpine.
2. **Place each `x-data` scope at the smallest element that contains all markup using the state.** One island per behavior; do not build a page-wide app object.
3. **Pick the visibility primitive:** `x-show` for toggles that must keep state and focus (menus, accordions); `x-if` for conditional DOM (filtered rows, dismissed alerts).
4. **Bind forms with `x-model`** and keep real `name` attributes so the form still posts without JS (see web-frontend-practices).
5. **Add transitions last** with `x-transition`; animation is polish, never the only affordance for a state change.
6. **Verify**: toggle each island, then reload and confirm initial state comes from the server; keyboard pass (Escape closes what it should); confirm no Alpine state is lost or stale after an htmx swap.

## State ownership: the htmx pairing rule
| State | Owner | Mechanism |
|---|---|---|
| Domain data (rows, totals, cart, permissions) | server | htmx fragment swap (web-htmx) |
| Transient UI state (open/closed, active tab, draft input, focus) | Alpine | `x-data` on the island |
| Optimistic UI (row highlight while a swap is in flight) | both, server wins | Alpine class during request, corrected by the swap |
| Anything two users must agree on | server | never Alpine |

The seam between the two libraries:
- Islands inside swapped content are re-initialized from the server-rendered markup — put initial values in the HTML (`x-data="{ open: false }"` plus rendered classes/values), never in a JS store that outlives the swap.
- Listen to `htmx:after:swap` (or use `x-init` in the fragment) when an island must react to new server content; do not poll or fetch to compensate.
- Never call `fetch()` for data an htmx endpoint already renders; the swap contract lives in web-htmx.

## x-data scopes
```html
<section x-data="{ open: false }">
  <button @click="open = !open" :aria-expanded="open">Details</button>
  <div x-show="open">…</div>
</section>
```
- Nest scopes freely; inner scopes shadow outer names, so keep names local (`open`, `query`, `qty`), not global (`appState`).
- Register reusable logic once with `Alpine.data('dropdown', () => ({ ... }))` instead of repeating inline objects on every element.
- A scope may be one element: `x-data="{ copied: false }"` on a copy button is idiomatic, not lazy.

## x-show vs x-if
| Directive | Mechanism | Use for | Watch out |
|---|---|---|---|
| `x-show` | toggles `display` | menus, accordions, validation hints — state and focus survive | element stays in the DOM; pair with `x-cloak` to avoid a pre-hydration flash |
| `x-if` | adds/removes DOM | filtered lists, dismissed alerts, anything that must leave the tab order | must wrap a single root element inside `<template x-if="…">` |

## x-model forms
- `x-model="form.email"` on inputs, selects, and textareas; keep the `name` attribute so the POST body is complete without JS.
- Modifiers: `x-model.lazy` (commit on change, not keystroke), `x-model.number` (numeric inputs), `x-model.debounce.300ms` (search-as-you-type feeding an htmx request).
- Client validation messages are Alpine state (`x-text="errors.email"`), but the server re-validates everything and error fragments from the server win over client messages (web-htmx 4xx convention).

## Transitions
```html
<div x-show="open"
     x-transition:enter="transition duration-150"
     x-transition:enter-start="opacity-0"
     x-transition:enter-end="opacity-100"
     x-transition:leave="transition duration-100"
     x-transition:leave-start="opacity-100"
     x-transition:leave-end="opacity-0">…</div>
```
- The shorthand `x-transition` (or `x-transition.duration.150ms`) is the default; write the long form only when enter and leave need different timing.
- Transitions work with `x-show`, `x-if`, and `x-cloak`; they are CSS-driven, so honor `prefers-reduced-motion` in the stylesheet (web-styling).

## Rules
- Never store server-owned state in Alpine or sync it with `fetch()`; server state moves only via htmx swaps.
- Every island must render its correct initial state from server markup — a reload must show the same truth as before the interaction.
- Never replace a form-and-link workflow with an Alpine app; the tier guard lives in web-frontend-practices.
- Interactive islands stay keyboard-operable: Escape closes menus and modals, and focus returns to the trigger.
- Add `x-cloak` (with `[x-cloak]{display:none}` in CSS) to every `x-show` element that could flash before hydration.

## Done when
- Each Alpine island has a local, named scope holding only transient UI state, and every state added has a row in the ownership table.
- Toggles, forms, and transitions are verified in the browser: keyboard pass, reload-state check, and a post-swap check inside htmx-updated regions.
- Forms still submit real values with JavaScript disabled; no `fetch()` duplicates an htmx endpoint.
