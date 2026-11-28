---
name: arch-render-diagnostics
description: Use when a render fails or produces broken output. Covers capturing syntax errors, missing dependencies, timeouts, missing glyphs, and unsupported options and reporting failures accurately instead of presenting unverified output. Not for Mermaid host quirks (see arch-mermaid-host-compatibility), acceptance gating (see arch-validate-syntax-rendering).
---

# Manage Render Failures and Diagnostics

## Scope
In: a render that failed, hung, or produced visibly broken output, and the
honest report that must come out of it.
Out (see other skills): Mermaid-local-vs-host divergence →
`arch-mermaid-host-compatibility`; the pass/fail gate itself →
`arch-validate-syntax-rendering`; CI wiring → `arch-render-automation`.

## Workflow
1. **Capture the failure evidence before touching anything**: exact command,
   tool + version (`plantuml -version`, `npx mmdc --version`), full stderr,
   exit code, and the offending source at the failing revision. A retried
   "it works now" with no capture is an un-diagnosed failure waiting to
   recur (see `arch-reproducible-rendering` for what versions should be).
2. **Classify by signature:**
   - *syntax error with line number* → source bug; fix the source, not the
     tool;
   - *`Failed to launch browser` / sandbox errors* → headless Chromium
     environment (see `arch-mermaid-rendering`);
   - *`dot: command not found` / Graphviz errors* → missing layout engine
     (see `arch-plantuml`, `arch-graphviz`);
   - *timeout / OOM on large diagrams* → size limits (`PLANTUML_LIMIT_SIZE`,
     node memory, `/dev/shm` for browser backends);
   - *empty 0-byte output with exit 0* → the treacherous class; the tool
     parsed but emitted nothing — re-run verbose and inspect the source
     structure;
   - *boxes/tofu glyphs* → missing font in the render environment (see
     `arch-reproducible-rendering`);
   - *unsupported option silently ignored* → version too old for the flag
     (check pinned version vs flag's introduction).
3. **Minimal repro**: strip the diagram to the failing fragment; a 5-line
   repro isolates tool bugs from source bugs and is what you keep if
   escalating upstream (see `arch-render-automation` for a repro harness).
4. **Fix at the right layer**: source bug → fix source; environment gap →
   fix the pinned environment; tool limitation → change notation or tool
   (see `arch-tooling-selection`) and record the gap. Never post-process
   broken output into looking right.
5. **Report honestly — the integrity rule.** A render that did not succeed
   is reported as failed, with the evidence from step 1. Never present a
   stale earlier render, a hand-edited SVG, or "probably fine" output as
   the result of a run that failed. If output is unverified, label it
   unverified (see `arch-review-assumptions`).
6. **Close the loop**: add the failure case to the smoke suite or pre-commit
   check so it cannot silently return (see `arch-render-automation`).

## Signature → cause table

| Signature | Usual cause | Owner skill |
|---|---|---|
| parse error line N | source syntax | notation/tool skill |
| browser launch failure | Chromium/sandbox | `arch-mermaid-rendering` |
| `dot not found` | missing Graphviz | `arch-plantuml` |
| 0-byte output, exit 0 | silent emit failure | this skill §2 |
| tofu boxes in output | missing font | `arch-reproducible-rendering` |
| flag ignored | version too old | `arch-reproducible-rendering` |

## Rules
- Never present unverified or stale output as a successful render (step 5
  is non-negotiable).
- Never fix a syntax error by changing renderers (step 4).
- Never close a failure without the repro captured and a regression check
  added (steps 3, 6).
- Never bump tool versions as a blind fix; diagnose first, then bump
  deliberately (see `arch-reproducible-rendering`).

## Done when
- Failure evidence (command, versions, stderr, source rev) is captured.
- The signature is classified and fixed at the correct layer.
- A minimal repro exists and now passes.
- The output presented is from the passing run, and a regression check is
  in place.
