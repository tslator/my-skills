---
name: arch-validate-syntax-rendering
description: Use when proving diagram source parses and renders with the selected tool and version. Covers checking that expected files exist and outputs are nonempty and visually legible. Not for notation semantics (see arch-validate-notation-semantics), failure triage (see arch-render-diagnostics).
---

# Validate Syntax and Rendering

## Scope
In: the automated gate — does the source parse, does it render, is the
output real and legible — run with the selected tool and pinned version.
Out (see other skills): whether the notation *means* the right thing →
`arch-validate-notation-semantics`; failure triage when the gate fails →
`arch-render-diagnostics`; cross-view agreement → `arch-validate-cross-view`.

## Workflow
1. **Define the gate inputs**: the source set (glob), the renderer + pinned
   version (from the environment record, see `arch-reproducible-rendering`),
   and the required output formats (from `arch-export-formats`).
2. **Parse check first, cheap and fast**: run the tool's parse-only mode
   where it exists (`plantuml -checkonly`, `mmdc` parse via render,
   `dot -Tcanon`, `d2 --check`) so syntax errors report per-file without
   full render cost.
3. **Render the full set** with the pinned stack, then run the mechanical
   checks on every expected output:
   - file exists for every source (name-matched);
   - size > threshold (a 42-byte "SVG" is an error page);
   - content sanity: SVG starts with `<svg` and contains text elements;
     PNG/PDF magic bytes correct;
   - exit code 0 for every invocation — and exit code alone never counts as
     proof (see `arch-render-diagnostics`).
4. **Legibility pass on outputs**: render at target scale and check the
   mechanical proxies — minimum font size in SVG metadata, no tofu glyph
   markers, no zero-dimension viewBox; then one human glance per new or
   changed diagram (see `arch-accessible-diagrams` for full criteria).
5. **Report per-file results**, not just a suite status: `file | parse |
   render | size | verdict`. A suite that "passes" while one file silently
   skipped is a broken gate (see `arch-render-diagnostics`).
6. **Wire it as a gate**: pre-commit or CI job that fails on any red row
   (see `arch-render-automation`); local runs use the same command so no
   surprise divergence.
7. **Verify the gate itself**: deliberately break one source and one
   dependency; the gate must go red — an untested gate is decoration.

## Gate report template

```text
diagrams/billing.mmd   parse ✅  render ✅  18.2KB svg  ✅
diagrams/saga.puml     parse ✅  render ❌  exit 1: dot not found
diagrams/er.d2         parse ❌  —          line 12: unexpected ':'
SUMMARY: 2/3 pass — gate RED
```

## Rules
- Never accept exit code alone as render success (step 3).
- Never run the gate with a different (newer) tool than the pinned one —
  green here, red in CI is worse than no gate (step 1).
- Never let a skipped file count as passed (step 5).
- Never extend the gate into notation review here; semantics are a separate
  check (see `arch-validate-notation-semantics`).

## Done when
- Every source file has parse + render results with size/content checks.
- All outputs exist, are nonempty, and pass mechanical legibility proxies.
- The report is per-file and the gate fails CI on any red row.
- The gate has been proven to fail on an injected fault.
