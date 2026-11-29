---
name: arch-offline-rendering
description: Use when rendering must work without network access or must not leak source. Covers vendoring includes, fonts, styles, and approved assets, disabling unintended network access, and avoiding public rendering endpoints for confidential source. Not for version pinning (see arch-reproducible-rendering), license review (see arch-asset-licensing).
---

# Support Offline and Isolated Rendering

## Scope
In: making the diagram toolchain render with no network egress — air-gapped
builds, regulated environments, and confidential architecture that must not
reach third-party services.
Out (see other skills): version pinning strategy → `arch-reproducible-rendering`;
license review of assets → `arch-asset-licensing`; per-tool commands →
`arch-mermaid-rendering`, `arch-plantuml`, `arch-graphviz`, `arch-d2`, and
`arch-umlet-rendering`.

## Workflow
1. **Audit current egress first.** Run the render pipeline with network
   monitoring (or in a network namespace with no route) and list every
   attempted fetch: remote `!include`s, PlantUML symbol servers, Mermaid
   CDN fallbacks, font downloads, icon hotlinks, Kroki public endpoints.
   Each hit is a leak path or a future outage (see `arch-render-diagnostics`).
2. **Vendor everything the render touches**: include libraries (C4-PlantUML
   at a tag → `vendor/`), fonts (installed, not downloaded at render time),
   style templates, icons and stencils (with provenance notes) — commit them
   or bake them into the render image (see `arch-reproducible-rendering`
   for pinning the vendored copies).
3. **Block the leak paths structurally**, not by convention: render in a
   container with no egress (`--network=none`), or firewall rules allowing
   only the internal Kroki mirror. A policy of "don't paste confidential
   diagrams into public renderers" fails the first busy Tuesday; the
   network policy cannot fail (see `arch-kroki-renderer` for the internal
   gateway).
4. **Ban public rendering endpoints for confidential source** — public
   Kroki instances, hosted PlantUML servers, diagram pastebins, AI render
   helpers. Where a workflow seems to need one, stand up the self-hosted
   equivalent instead (the internal gateway is owned by
   `arch-kroki-renderer`).
5. **Handle the offline-install problem**: pre-bake npm/maven artifacts into
   the image or an internal mirror (`npm --offline`, local Maven repo for
   `plantuml.jar`); document the bootstrap procedure for a fresh isolated
   machine (see `arch-reproducible-rendering` installation docs).
6. **Verify by test, not inspection**: run the full render suite with egress
   disabled; success with zero connection attempts is the only proof. Add
   this as a CI job so a newly introduced remote include fails the build
   (see `arch-render-automation`).

## Egress audit checklist

| Check | Pass condition |
|---|---|
| `!include` / `import` targets | all relative paths into `vendor/` |
| font references | resolve locally (`fc-match`), no downloads |
| icon/`icon:` URLs | local files only, provenance recorded |
| renderer endpoints | internal hosts only, or none |
| full-suite render with `--network=none` | exit 0, outputs nonempty |

## Rules
- Never treat "we told the team" as an isolation control; enforce at the
  network layer (step 3).
- Never vendor an asset without its license recorded — vendoring is not
  licensing (see `arch-asset-licensing`).
- Never let a convenience remote include into committed source (step 6 gate).
- Never confuse offline capability with pinning; both are needed, they are
  different contracts (see `arch-reproducible-rendering`).

## Done when
- The egress audit is clean or every remaining hit is justified and logged.
- All includes, fonts, styles, and assets are vendored at pinned revisions.
- Renders succeed with networking disabled, as a repeatable CI check.
- Confidential-source policy names the self-hosted alternatives in use.
