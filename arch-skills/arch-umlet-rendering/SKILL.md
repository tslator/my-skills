---
name: arch-umlet-rendering
description: Use when exporting UMLet diagrams to vector or raster formats. Covers the UMLet command-line workflow and a self-hosted Kroki UMLet backend for batch rendering. Not for operating the Kroki gateway itself (see arch-kroki-renderer), authoring and palettes (see arch-umlet-authoring).
---

# Render UMLet Diagrams

## Scope
In: `.uxf` sources that must be exported to SVG/PNG/PDF, singly or in batch.
Out (see other skills): authoring and palette work → `arch-umlet-authoring`;
running the Kroki service itself → `arch-kroki-renderer`; format choice
policy → `arch-export-formats`; failure triage across tools →
`arch-render-diagnostics`.

## Workflow
1. **Prefer the UMLet CLI when installed.** UMLet ships a command-line
   exporter: `umlet-cli -scale=1.0 -format=svg -language=en -output=out.svg
   in.uxf`. Formats: `png`, `jpg`, `gif`, `svg`, `eps`, `pdf`. Check the
   installed version's help for the exact flag set; record the version (see
   `arch-reproducible-rendering`).
2. **Headless environments.** The CLI needs a display; on servers/CI run it
   under `xvfb-run` (`xvfb-run -a umlet-cli ...`) or use the Kroki route
   below. Java is the only hard dependency — pin the JDK alongside the tool
   (see `arch-reproducible-rendering`).
3. **Batch export** with a loop over the diagram directory:
   `for f in diagrams/*.uxf; do umlet-cli -format=svg -output="dist/$(basename
   "$f" .uxf).svg" "$f"; done` — then verify every output exists and is
   nonempty (see `arch-validate-syntax-rendering`).
4. **Self-hosted Kroki as the alternative backend.** When no UMLet desktop
   install is available (containers, CI), a self-hosted Kroki exposes a UMLet
   backend: POST the `.uxf` content to `/umlet/svg` (or `png`). The gateway
   setup itself is owned by `arch-kroki-renderer`; here, verify the UMLet
   backend specifically — render one known diagram and compare against the
   desktop CLI output for fidelity drift.
5. **Fidelity checks on export.** UMLet SVG export can rasterize or drop
   custom Java elements differently than the editor shows them; open each
   exported SVG once (or diff dimensions/size against a known-good baseline)
   before shipping (see `arch-render-diagnostics`).
6. **Scale and legibility.** Export at the scale the target medium needs
   (`-scale=2.0` for print); check text size at final placement (see
   `arch-accessible-diagrams`, `arch-export-formats`).
7. **Verify**: every source has an output; outputs are nonempty; one spot
   check per batch opens the render and matches the `.uxf` (arrows attached,
   custom elements drawn).

## Invocation reference

```bash
# desktop CLI, single file
umlet-cli -format=svg -scale=1.0 -output=out.svg in.uxf

# CI without display
xvfb-run -a umlet-cli -format=png -output=out.png in.uxf

# self-hosted Kroki UMLet backend
curl -sf -X POST http://localhost:8000/umlet/svg -H 'Content-Type: text/plain' \
  --data-binary @in.uxf -o out.svg
```

## Rules
- Never send confidential `.uxf` sources to public rendering endpoints;
  self-host only (see `arch-offline-rendering`, `arch-kroki-renderer`).
- Never treat exit code alone as success; check the output file (see
  `arch-validate-syntax-rendering`).
- Never mix desktop-CLI and Kroki outputs in one deliverable set without
  comparing fidelity — they can drift (step 4).
- Never leave export scale/format unpinned across a set (see
  `arch-acceptance-criteria`).

## Done when
- Every `.uxf` source has a verified, nonempty render in the required format.
- The renderer path (CLI version or Kroki backend) is recorded per artifact.
- Custom-element fidelity was spot-checked in the exported output.
- Batch parameters are pinned and reproducible in CI.
