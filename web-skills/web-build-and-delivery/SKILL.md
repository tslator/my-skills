---
name: web-build-and-delivery
description: Use when choosing how frontend assets are built and shipped. Covers CDN vs npm vs vendored scripts, ES modules, cache busting and fingerprinting, htmx extension loading, no-build-first default. Not for the local dev loop (see web-project-setup), interactivity tier decisions (see web-frontend-practices).
---

# Build and Delivery

## Scope
In: how frontend assets are obtained, built (or not), versioned, and served — CDN vs npm vs vendored scripts, ES modules, cache busting/fingerprinting, htmx core and extension loading.
Out (see other skills): dev server and reload loop → web-project-setup; how much JS the app needs → web-frontend-practices; template rendering → web-templating; CSP for script sources → web-frontend-security; end-to-end verification → web-frontend-testing.

## Workflow
1. **Start with no-build.** If the app is tier 1–2 (server-rendered + htmx, see web-frontend-practices), the default is zero build steps: hand-written CSS/JS served statically, libraries loaded as plain scripts or ES modules.
2. **Pick how each library is obtained** (table below); record every library and its delivery mode in the README approved-libraries list.
3. **Serve ES modules natively** for your own JS: `<script type="module" src="/static/app.js">`, real `import` statements, no bundler until bundle size or transform needs are measured and recorded.
4. **Add fingerprinting before long cache headers.** Content-hashed filenames (`app.3f2a9c.js`) with `Cache-Control: max-age=31536000, immutable`; HTML stays uncached.
5. **Load htmx and extensions deliberately** (below): pin exact versions, self-host in production rather than hot-linking.
6. **Verify**: hard-reload a page after changing an asset and confirm the filename hash changed; run the site with the CDN blocked to prove production does not depend on it.

## Asset delivery modes
| Mode | What | Use when | Watch out |
|---|---|---|---|
| CDN link | `<script src="https://cdn.example.com/htmx.org@2.0.4/...">` | prototypes, demos, quick starts | outage takes down your app; supply-chain drift; blocked in enterprise networks |
| npm + bundler | `npm i` then esbuild/vite/rollup output | many deps, transforms (TS/JSX), tree-shaking pays | adds a build step and lockfile churn — needs a measured reason |
| Vendored script | commit the exact file to `static/vendor/htmx-2.0.4.min.js` | small library set (htmx, Alpine), no-build default | you own updates: bump by replacing the file and the version in its name |

Default for htmx-sized stacks: vendored, self-hosted, pinned. Upgrade is one deliberate commit, and the site works offline-intranet.

## ES modules
- Own code: `type="module"` with relative imports; modules are deferred by default, so no `defer` or body-end tricks are needed.
- Vendored libraries that are not modules (classic htmx build) load as plain `<script defer>` before the module entry point.
- Skip bundlers until you need one: no TypeScript, no bare-specifier imports, no code-splitting requirement → no build step. When a bundler is justified, esbuild or vite first; record the justification in the README.

## Cache busting and fingerprinting
| Asset | Filename | Cache header |
|---|---|---|
| HTML | stable | `no-cache` (revalidate every time) |
| JS/CSS/images | content hash in name | `max-age=31536000, immutable` |
| htmx vendored file | version in name (`htmx-2.0.4.min.js`) | `max-age=31536000, immutable` |

Fingerprinting options, cheapest first: manual version-in-name (fine at no-build scale) → template helper reading a build manifest → bundler hash output. Never solve staleness with query-string `?v=` alone if intermediaries strip it; hash the filename.

## htmx extension loading
```html
<script defer src="/static/vendor/htmx-2.0.4.min.js"></script>
<script defer src="/static/vendor/sse-2.0.4.min.js"></script>
<!-- then opt elements in: hx-ext="sse" (see web-realtime-updates) -->
```
- Pin the extension to the same version as htmx core; extensions ship with the htmx release.
- Load only extensions used by a page — each is a separate file; a global script block in the base template is the place to keep the list short (template side: web-templating).
- Self-host in production; CDN loading is for prototypes only.

## Rules
- No build step without a recorded, measured justification in the README; no-build is the default.
- Every third-party script is pinned to an exact version and self-hosted in production; no floating `@latest` CDN URLs.
- Long-lived cache headers only on content-hashed or version-named filenames; HTML is never cached long.
- The approved-libraries list in the README is the whitelist; adding a script is a README change first (see web-frontend-practices).
- CSP must match the delivery mode — self-hosted scripts mean no `'unsafe-inline'` escape hatch (see web-frontend-security).

## Done when
- Every asset has a delivery mode and a pinned version recorded in the README.
- Static assets are fingerprinted with immutable cache headers; HTML revalidates.
- htmx core and each loaded extension are self-hosted, version-pinned, and verified with the CDN blocked.
- `python3 scripts/check_skills.py` passes and a hard reload shows the new hashed filenames.
