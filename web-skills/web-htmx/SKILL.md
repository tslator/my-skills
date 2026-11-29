---
name: web-htmx
description: Use when building or modifying htmx-powered hypermedia UIs. Covers hx-get/post/put/delete and hx-boost, hx-target/hx-swap strategies, out-of-band swaps, hx-trigger and polling, hx-indicator and request states, HTMX-* request headers and 204/4xx response conventions, CSRF via hx-headers, SSE/WebSocket extensions. Not for server-side template rendering (see web-templating), client-only interactivity (see web-alpine-js), realtime transport design (see web-realtime-updates), swap-target XSS policy (see web-frontend-security).
---

# htmx Hypermedia UIs

## Scope
In: htmx attribute usage, swap strategy selection, server-side response conventions, htmx extensions (SSE, WebSocket, headers), request-state UX.
Out (see other skills): HTML fragment rendering → web-templating; client-only state and transitions → web-alpine-js; SSE/WebSocket transport design → web-realtime-updates; CSRF/XSS policy → web-frontend-security; browser test flows → web-frontend-testing.

## Workflow
1. **Start from a plain form or link.** Write the endpoint so it works without JS first, then attach htmx attributes to upgrade it (progressive enhancement, see web-frontend-practices).
2. **Pick the interaction primitive:**
   - `hx-boost="true"` on a container for mostly-page-navigation apps — one attribute upgrades all links and forms inside.
   - Per-element `hx-get`/`hx-post`/`hx-put`/`hx-delete` for in-place fragments (dropdowns, tables, inline edit).
3. **Set target and swap explicitly.** Pair every request attribute with an intentional `hx-target` and `hx-swap` (table below); never rely on the default `innerHTML`-into-self for non-obvious layouts.
4. **Return fragments, not JSON.** The endpoint renders the same partial used on full page load (see web-templating): requests without `HX-Request` render the full shell, htmx requests render the fragment only.
5. **Signal state.** Attach `hx-indicator` to every swap with visible latency; use `hx-disable` during submit to block double posts.
6. **Trigger deliberately.** Default events suit clicks and submits; use `load`,
   `revealed`, `keyup changed delay:500ms`, or `every:Ns` only when the interaction
   demands it. Polling is appropriate for low-frequency, low-stakes freshness when
   a persistent stream adds no value; route the transport decision to
   web-realtime-updates when freshness requires push.
7. **Verify**: enable the event log (`htmx.logAll()` in dev) and confirm request URL, target, swap, and status for each interaction in the browser.

## Swap strategy selection
| hx-swap | Use for |
|---|---|
| `innerHTML` (default) | replacing a container's content |
| `outerHTML` | replacing the element itself (rows, list items) — the target must carry an id |
| `beforeend` / `afterbegin` | appending/prepending (infinite scroll, comment lists) |
| `delete` | removing a targeted row or panel |
| `none` | side-effect-only requests, e.g. analytics pings with `hx-on::after-request` |

Out-of-band updates: render the extra fragment in the same response with `hx-swap-oob="true"` (or `#selector`) for each second target — e.g. a "delete row" response swaps the row `delete` and the count `outerHTML`.

## Server response conventions
| Situation | Response |
|---|---|
| Fragment to swap | 200 + HTML fragment |
| Success, nothing to render | 204 No Content |
| Validation error | 4xx + error fragment swapped into the form area |
| Session expired | 401 + login fragment, or `HX-Redirect` header |
| Swap somewhere else | `HX-Retarget` / `HX-Reswap` response headers |
| Update URL without navigating | `HX-Push-Url` response header |

Detect htmx requests via the `HX-Request: true` header; `HX-Current-Path` gives the client's URL for relative redirects.

## CSRF and shared headers
```html
<body hx-headers='{"X-CSRFToken": "{{ csrf_token }}"}'>
```
Send the CSRF token (or auth token) via `hx-headers` on a stable ancestor so every request inherits it. Never place secrets in `hx-vals` — attributes are readable in the DOM; full policy in web-frontend-security.

## Realtime extensions
- SSE: `hx-ext="sse"` + `sse-swap="topic"` on an element fed by one server-sent-events URL — server-pushed updates without polling.
- WebSocket: `hx-ext="ws"` + `ws-connect` / `ws-send` for bidirectional chat or collaboration UIs.
Transport selection, reconnect, and backpressure live in web-realtime-updates.

## Rules
- Never return JSON to an htmx request; the swap contract is an HTML fragment (or 204/4xx).
- Every `hx-swap` choice is explicit where the default target would surprise; `outerHTML` targets always carry an id.
- Polling intervals derive from acceptable staleness and server load and carry a
  justification; SSE is preferred only when the freshness or push requirement
  warrants its connection cost.
- Forms keep working with JS disabled: real `action`/`method` attributes under `hx-boost` or alongside hx verbs.
- Do not re-swap focus- or scroll-sensitive regions without `scroll:`/`show:` modifiers or `hx-preserve`.

## Done when
- Each htmx interaction has an explicit target and swap, verified in the browser with the event log.
- Endpoints return fragments for `HX-Request` and full pages otherwise; 204/4xx conventions followed.
- CSRF header wired via `hx-headers`; indicators attached to every visible-latency action.
- Core workflow still works with JavaScript disabled where the feature allows.
