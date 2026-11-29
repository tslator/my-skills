---
name: web-frontend-security
description: Use when hardening browser-facing web applications. Covers CSP, CSRF token wiring with htmx hx-headers, XSS review of swap targets and hx-vals, cookie flags, security response headers. Not for htmx attribute usage (see web-htmx), server-side secret management (out of scope for v1).
---

# Frontend Security

## Scope
In: Content Security Policy design and rollout, CSRF token wiring for htmx and plain forms, XSS review of swap targets and htmx attributes, cookie flags, security response headers.
Out (see other skills): htmx attribute mechanics and swap conventions → web-htmx; template escaping mechanics → web-templating; contrast/focus floor → web-frontend-practices; browser test automation → web-frontend-testing; server-side secret management → out of scope for v1.

## Workflow
1. **Inventory trust boundaries first.** List every place server-rendered or swapped HTML includes user data (comments, usernames, htmx fragments). Each one is an XSS candidate reviewed in step 4.
2. **Wire CSRF.** Server issues a per-session token; templates render it in a hidden form field and expose it to htmx via `hx-headers` on a stable ancestor (snippet below). The server rejects state-changing requests without a matching token.
3. **Deploy CSP in report-only**, fix violations until the report stream is clean, then enforce with `Content-Security-Policy`. Start from the strict production target below. Where legacy inline style or script behavior blocks rollout, use the separately labeled temporary compatibility posture only in `Content-Security-Policy-Report-Only`; record an owner and removal date, and replace each inline use with an external file, a per-response nonce, or a known source hash before enforcement. Do not weaken the enforced production policy just to preserve inline code.
4. **Review swap targets and hx attributes.** Any element whose content is replaced by an htmx swap must receive only server-escaped fragments; scan templates for user data interpolated into `hx-vals`, `hx-attrs`, or URLs (table below).
5. **Set cookie flags** on every cookie the app sets (table below), and verify with devtools → Application → Cookies.
6. **Add the remaining response headers** (table below) at the framework or reverse-proxy layer so no route can forget them.
7. **Verify**: run a CSP check (browser console clean, or securityheaders.com locally), submit a form with the CSRF token stripped and confirm 4xx, and inject `<img src=x onerror=alert(1)>` into one representative swap path and confirm it renders inert.

## CSRF wiring with htmx
```html
<body hx-headers='{"X-CSRFToken": "{{ csrf_token }}"}'>
  <!-- plain forms keep their hidden field too: -->
  <form method="post" action="/notes">
    <input type="hidden" name="csrf_token" value="{{ csrf_token }}">
    ...
  </form>
</body>
```
- Put `hx-headers` on `<body>` (or the app shell) so every htmx request inherits the token; do not repeat it per element.
- The server checks the header for htmx `hx-post/put/delete` requests and the form field for full-page posts; either may satisfy a request, never neither.
- Rotate the token on login and privilege change; a stale token must produce a 4xx with a re-fetch hint, not a silent failure.

## XSS review of swap surfaces
| Surface | Risk | Rule |
|---|---|---|
| htmx swap target | fragment contains unescaped user data | server renders fragments with autoescaping on (web-templating); never build swap HTML client-side from JSON |
| `hx-vals='{"note": "{{ note }}"}'` | attribute injection breaks out of the JSON/attribute | never interpolate user data into hx attributes; send ids and re-fetch server-side |
| `hx-get="/items/{{ user_input }}"` | URL/attribute injection | whitelist or encode path segments server-side |
| `hx-on::*` handlers | inline JS touching user data | avoid; move behavior to a CSP-compliant external script |
| `HX-Redirect` / `HX-Push-Url` values | open redirect | validate targets against a same-origin allowlist server-side |

## Cookie flags
| Cookie | Required flags |
|---|---|
| Session/auth | `HttpOnly`, `Secure`, `SameSite=Lax` (or `Strict` if no cross-site entry points) |
| CSRF token | `Secure`, `SameSite=Lax`; deliberately **not** `HttpOnly` so `hx-headers`/JS can read it |
| Analytics/preferences | `Secure`, `SameSite=Lax`; never carry authority |

Never widen a cookie's `Domain` beyond what is needed (`example.com` when `www.example.com` suffices is a bug).

## Security response headers
| Header | Baseline value | Notes |
|---|---|---|
| `Content-Security-Policy` | see below | enforce only after report-only is clean |
| `Content-Security-Policy-Report-Only` | same policy + `report-uri /csp-report` | keep during rollout |
| `X-Content-Type-Options` | `nosniff` | always |
| `Referrer-Policy` | `strict-origin-when-cross-origin` | always |
| `X-Frame-Options` | `DENY` (or rely on CSP `frame-ancestors`) | embeds need an explicit allowlist |
| `Permissions-Policy` | disable unused features: `geolocation=(), camera=(), microphone=()` | shrink browser capability surface |

```
Content-Security-Policy: default-src 'self'; script-src 'self';
  style-src 'self'; img-src 'self' data:;
  connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'
```
- This is the strict production target: no `unsafe-inline` or `unsafe-eval`. Prefer external files; when a specific framework or server-rendered element requires inline code, use a fresh per-response nonce for executable scripts or a reviewed hash for a fixed source, and test the exact CSP in each supported browser. A report-only compatibility posture may temporarily include `'unsafe-inline'` in `style-src` while violations are measured, but it is not an enforced production baseline and must be removed on schedule.
- `form-action 'self'` and `base-uri 'self'` close the two headers attackers add via injected markup.
- If htmx's SSE/WebSocket extensions are used (web-realtime-updates), add their origins to `connect-src` explicitly — never with `*`.

## Rules
- Never place secrets, tokens, or user data in `hx-vals`, `hx-attrs`, or any DOM-readable attribute; attributes are public.
- Never disable or bypass CSRF checks for htmx routes; they mutate state and are checked exactly like form posts.
- Never ship `unsafe-inline`, `unsafe-eval`, or wildcard `connect-src`/`default-src` in an enforced production CSP. Temporary compatibility exceptions stay report-only with an owner and removal date.
- Every cookie is created with explicit flags; a cookie without `Secure` never ships, and auth cookies are always `HttpOnly`.
- Security headers are set centrally (middleware or proxy) so routes cannot opt out; per-route exceptions need a written justification.
- Swap endpoints render only escaped fragments (web-templating escaping policy); a client-side HTML assembly from JSON is a review reject.

## Done when
- Enforced CSP (post report-only burn-in) matches the strict target, blocks inline script by default, and the console shows no unexpected violations on core pages. Any nonce/hash exception is limited and documented.
- State-changing requests without a valid CSRF token are rejected with 4xx, for both htmx headers and form fields.
- The XSS probe renders inert in every swap surface, and no template interpolates user data into hx attributes.
- All cookies show the required flags in devtools, and every response carries the header table above.
