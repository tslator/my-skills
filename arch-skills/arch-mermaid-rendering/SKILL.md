---
name: arch-mermaid-rendering
description: Use when rendering Mermaid source to SVG, PNG, or PDF without a hosted service. Covers CLI setup, browser dependencies, and font configuration. Not for documentation-host debugging (see arch-mermaid-host-compatibility), general format selection (see arch-export-formats).
---

# Render Mermaid Locally and Headlessly

## Scope
In: Mermaid source files that must be rendered to SVG/PNG/PDF on a local or CI
machine.
Out (see other skills): host-side rendering differences →
`arch-mermaid-host-compatibility`; choosing which format to ship →
`arch-export-formats`; generic failure triage across tools →
`arch-render-diagnostics`; gateway-based rendering → `arch-kroki-renderer`.

## Workflow
1. **Install the CLI pinned.** The renderer is
   `@mermaid-js/mermaid-cli` (`mmdc`), a free/open-source package that drives a
   headless Chromium via Puppeteer. Pin it:
   `npx -p @mermaid-js/mermaid-cli@<x.y.z> mmdc -i in.mmd -o out.svg`.
   Record the pinned version (see `arch-reproducible-rendering`).
2. **Provide the browser dependency.** Puppeteer downloads Chromium on first
   install; in restricted environments set `PUPPETEER_EXECUTABLE_PATH` to a
   system Chromium instead of letting it fetch (see `arch-offline-rendering`).
   In containers running as root, pass a puppeteer config:
   `{"args": ["--no-sandbox"]}` via `-p puppeteer-config.json`.
3. **Choose output deliberately.** SVG for docs (scalable, text search), PNG
   for chat/ticket paste (`-w 1600 -s 2` for size), PDF for print (see
   `arch-export-formats`). Add `-b white` (or a theme) — the default
   transparent background disappears on dark viewers.
4. **Control fonts explicitly.** Headless rendering uses whatever fonts exist
   on the machine; install the required font or pass a `themeCSS`/`theme`
   setting so CI output matches local output (missing glyphs render as boxes).
5. **Batch render** with a loop over `docs/diagrams/*.mmd`, writing artifacts
   beside sources or into a build directory per `arch-diagram-source-control`.
6. **Verify**: every expected output file exists, is nonempty, and opens; spot
   one SVG in a browser for font and label integrity (see
   `arch-validate-syntax-rendering`).

## Invocation reference

```bash
# single file, pinned, deterministic background
npx -p @mermaid-js/mermaid-cli@11.4.2 mmdc \
  -i billing.mmd -o billing.svg -b white \
  -p puppeteer-config.json

# puppeteer-config.json (root-in-container safe)
{ "args": ["--no-sandbox", "--disable-setuid-sandbox"] }
```

## Failure signatures

| Symptom | Likely cause |
|---|---|
| `Failed to launch the browser process` | missing Chromium or sandbox denial |
| Empty 0-byte output | parse error printed above the crash |
| Boxes instead of glyphs | font missing in headless environment |
| Output differs CI vs local | unpinned version or different font set |

## Rules
- Never render through a public hosted endpoint for confidential architecture
  source; local CLI or `arch-kroki-renderer` only.
- Never leave the Mermaid version unpinned in CI (see `arch-reproducible-rendering`).
- Never treat a zero-exit-code alone as success; check the output file exists
  and is nonempty (see `arch-validate-syntax-rendering`).
- Never install renderer dependencies into a system Python/Node environment;
  use a project-local or container environment.

## Done when
- Every source file has a rendered artifact that exists and is nonempty.
- The pinned CLI version and browser dependency source are recorded.
- Fonts render correctly in the output (no glyph boxes).
- CI and local invocations use identical pinned parameters.
