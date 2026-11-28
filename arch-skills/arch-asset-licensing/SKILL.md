---
name: arch-asset-licensing
description: Use when adding tools, layout engines, plugins, fonts, stencils, or icons to the diagram toolchain. Covers checking each asset's license separately and excluding terms that conflict with the free/open-source-only requirement. Not for capability-based tool choice (see arch-tooling-selection), vendoring mechanics (see arch-offline-rendering).
---

# Manage Asset and Dependency Licensing

## Scope
In: every asset entering the diagram toolchain — renderer, layout engine,
plugin, macro library, font, stencil pack, icon set — and its license terms.
Out (see other skills): choosing tools by capability →
`arch-tooling-selection`; the mechanics of vendoring approved assets →
`arch-offline-rendering`.

## Workflow
1. **One asset, one check.** The global rule (free/open-source only) applies
   per asset, not per ecosystem: an open-source editor with a paid-only
   plugin, an open renderer that shells out to a proprietary engine, or an
   "icon pack for designers" with a restrictive EULA each fail separately.
   Check the actual license file of the version you use, not the project's
   marketing page (see `arch-tooling-selection` for the filter definition).
2. **Classify what you find:**
   - *permissive* (MIT, Apache-2.0, BSD, ISC, OFL for fonts) — usable,
     attribution obligations noted;
   - *copyleft* (GPL, AGPL) — usable for tooling but check distribution
     implications (AGPL renderers used as network services deserve legal
     review);
   - *restricted/proprietary* (CC-BY-NC for assets, provider icon EULAs,
     "free for personal use", trial plugins) — excluded;
   - *unknown* — treated as excluded until proven (silence is not a license).
3. **Watch the classic traps**: cloud-provider icon packs (trademark/EULA
   limits), fonts bundled in images that are OFL but the *document
   embedding* has no font-exception issue (OFL is fine; "desktop license
   sold per seat" is not), npm packages that download proprietary binaries
   at install (check postinstall behavior), and D2's proprietary TALA engine
   beside its open core (see `arch-d2`).
4. **Record a provenance ledger** beside the toolchain: asset, version,
   license, source URL, check date, checker. Vendored copies carry a
   `LICENSE` file next to them (see `arch-offline-rendering` for the
   vendoring step — approval precedes vendoring, not the reverse).
5. **Re-check on bump.** Licenses change between versions (open cores add
   paid tiers; fonts relicense); the version-bump PR includes the license
   diff of the bumped asset (see `arch-reproducible-rendering`).
6. **Enforce mechanically where possible**: license scanners over the vendored
   tree and package manifests (e.g., `license-checker`, `pip-licenses`,
   `cargo about`, font metadata checks) wired into CI (see
   `arch-render-automation`), with the restricted list as deny rules.
7. **Verify**: every asset in the render environment appears in the ledger
   with a permissive (or legally reviewed copyleft) status; spot-check two
   entries against upstream.

## Ledger template

| Asset | Version | License | Status | Checked |
|---|---|---|---|---|
| plantuml.jar | 1.2024.8 | GPL-2.0 | ok (internal tool) | 2026-11 |
| Inter font | 4.0 | OFL-1.1 | ok | 2026-11 |
| aws-icons-pack | — | provider EULA | excluded | 2026-11 |
| d2 | 0.6.6 | MPL-2.0 core | ok (TALA unused) | 2026-11 |

## Rules
- Never approve by ecosystem reputation; approve by the license file of the
  exact version (steps 1–2).
- Never vendor before approval; vendoring an unlicensed asset compounds the
  problem (step 4).
- Never treat "free" as "free/open-source"; free-as-in-beer tiers and
  non-commercial licenses are excluded (step 2).
- Never skip the re-check on version bumps (step 5).

## Done when
- Every toolchain asset has a ledger row with license and check date.
- Restricted and unknown assets are excluded from the environment.
- CI license scan passes on the vendored tree and manifests.
- Bump procedure includes the license diff.
