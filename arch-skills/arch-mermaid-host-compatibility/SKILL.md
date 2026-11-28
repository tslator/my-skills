---
name: arch-mermaid-host-compatibility
description: Use when Mermaid renders locally but breaks or differs on a documentation host. Covers parser errors, escaping, unsupported features, security settings, and renderer-version differences, validated in both local renderer and target host. Not for general render-failure triage (see arch-render-diagnostics), local CLI setup (see arch-mermaid-rendering).
---

# Diagnose Mermaid Host Compatibility

## Scope
In: a Mermaid diagram that parses in one environment and fails or renders
differently in another (GitHub, GitLab, static-site plugin, wiki).
Out (see other skills): local CLI installation and rendering mechanics →
`arch-mermaid-rendering`; failures in non-Mermaid renderers →
`arch-render-diagnostics`; choosing the tool for a host →
`arch-tooling-selection`.

## Workflow
1. **Identify the host's actual renderer.** Each host bundles its own Mermaid
   version: check the host's docs or render a version probe (a construct unique
   to a version, e.g., `stateDiagram-v2` vs `stateDiagram`). Record the host's
   effective version next to your pinned local version.
2. **Reproduce with the host's version locally.** Install the host's Mermaid
   version via the CLI (see `arch-mermaid-rendering`) and render. If it fails
   locally at that version, it is a source problem; if it renders, it is a host
   policy problem.
3. **Classify the failure:**
   - *Parse error at line N* → unsupported construct or escaping (steps 4–5).
   - *Renders but stripped/altered* → security settings (step 6).
   - *Layout differs* → version drift in layout engine; accept or pin lower.
4. **Audit escaping.** The classic host-only failures: unquoted parentheses,
   colons, `#`, and quotes inside labels. Wrap risky labels in `"` quotes:
   `A["process (async)"]`. In `sequenceDiagram`, text after `:` ends at the
   next unescaped special; keep message text plain.
5. **Audit feature support.** Newer constructs (sequence `box`, class
   `@click`-free annotations, `architecture-beta`, `config` directives) may not
   exist in the host's version. Replace with the oldest construct that carries
   the meaning, and note the omission in the source header.
6. **Audit security settings.** Hosts run Mermaid with `securityLevel: strict`
   or `sandbox`; that silently disables `click` callbacks, `htmlLabels`, and
   HTML in labels. Never rely on those on a host you do not operate.
7. **Verify both ends**: the fixed source renders identically enough on local
   pinned version *and* on the host preview before shipping.

## Host check matrix (fill per project)

| Host | Bundled Mermaid | securityLevel | Known gaps |
|---|---|---|---|
| GitHub Markdown | check current release notes | strict | newest syntax lags |
| GitLab Wiki | check instance version | strict | click/HTML disabled |
| Static site plugin | plugin-pinned version | configurable | plugin update cadence |

## Rules
- Never declare a diagram "works" from local rendering alone; acceptance
  includes the target host (see `arch-acceptance-criteria`).
- Never downgrade meaning to satisfy a host silently; if a construct is
  dropped, record it in the source header.
- Never use `click`, scripts, or HTML labels on hosts you do not control.
- Never chase pixel-identical layout across versions; verify meaning and
  labels, not coordinates.

## Done when
- The host's effective Mermaid version is recorded next to the local pin.
- The diagram parses and renders on both local pinned version and host.
- All dropped or replaced constructs are listed in the source header.
- The fix is reproducible by a fresh session with the recorded versions.
