---
name: arch-kroki-renderer
description: Use when standing up or operating a self-hosted Kroki rendering gateway. Covers enabling backends per diagram language and verifying each backend and output format separately. Not for native per-tool CLIs (see arch-mermaid-rendering, arch-plantuml, arch-umlet-rendering, arch-graphviz, arch-d2), environment pinning (see arch-reproducible-rendering).
---

# Operate a Self-Hosted Kroki Renderer

## Scope
In: deploying and operating a self-hosted Kroki instance that renders many
diagram languages (Mermaid, PlantUML, Graphviz, D2, UMLet, …) behind one HTTP
gateway.
Out (see other skills): native per-tool CLIs (`arch-mermaid-rendering`,
`arch-plantuml`, `arch-umlet-rendering`, `arch-graphviz`, `arch-d2`); version-pinning discipline across
environments → `arch-reproducible-rendering`; air-gap vendoring →
`arch-offline-rendering`.

## Workflow
1. **Deploy the official free/open-source image**: `docker run -p 8000:8000
   yuzutech/kroki` plus one companion image per heavyweight backend
   (`yuzutech/kroki-browsers` for Mermaid, `yuzutech/kroki-plantuml`, …).
   Pin image tags — `latest` silently changes renderers under you (see
   `arch-reproducible-rendering`).
2. **Enable only the languages you use.** Configure `KROKI_SAFE_MODE` and the
   enabled-diagram list (or expose only the routes you verified); every
   enabled backend is attack surface and maintenance load. Requesting a
   disabled language returns an explicit error — that is correct behavior,
   not a bug to paper over.
3. **Verify each backend × format pair separately.** A working `/mermaid/svg`
   says nothing about `/plantuml/png` or `/umlet/svg`. Build a smoke matrix:
   one known-good source per language × each format you intend to use
   (svg/png/pdf…), assert HTTP 200, nonempty body, and expected content
   type; run it after every image bump (see `arch-validate-syntax-rendering`).
4. **Watch the browser backends.** Mermaid and PlantUML-with-graphviz need
   the companion containers (headless Chromium / Graphviz); common failures
   are missing shared memory (`/dev/shm` size), fonts, and sandbox flags —
   record the working compose file (see `arch-reproducible-rendering`).
5. **Set operational limits**: request size caps, timeouts, and rate limits
   so one huge diagram cannot starve the gateway; log request paths and
   status codes (not diagram content) for capacity review (see
   `arch-render-diagnostics`).
6. **Confidentiality stance**: a self-hosted gateway exists so sources never
   leave your boundary — keep it off the public internet, and treat any
   public Kroki endpoint as forbidden for confidential work (see
   `arch-offline-rendering`).
7. **Verify operation**: smoke matrix green; restart resilience (containers
   come back with the same versions); one end-to-end client call per enabled
   language from the actual consumer (docs build, CI job).

## Smoke-matrix template

| Language | svg | png | pdf | last verified |
|---|---|---|---|---|
| mermaid | ✅ | ✅ | n/a | 2026-11-28 |
| plantuml | ✅ | ✅ | ✅ | 2026-11-28 |
| umlet | ✅ | ✅ | — | 2026-11-28 |

## Rules
- Never run `latest` tags in a rendering pipeline; pin and bump deliberately
  (see `arch-reproducible-rendering`).
- Never declare the gateway "working" from one language's success (step 3).
- Never route confidential sources through public endpoints (step 6).
- Never enable backends without a consumer; untested backends rot silently.

## Done when
- Image tags pinned; only required languages enabled.
- Backend × format smoke matrix passes and is re-runnable as a script.
- Resource limits and logging configured; browser-backend quirks documented.
- Consumers (docs/CI) call the gateway successfully end-to-end.
