---
name: arch-export-formats
description: Use when selecting output formats for a diagram deliverable. Covers SVG for scalable documentation, PNG for broad compatibility, and PDF for print, verified per backend rather than assumed. Not for failure triage (see arch-render-diagnostics), legibility review (see arch-accessible-diagrams).
---

# Choose and Verify Export Formats

## Scope
In: deciding which render formats a deliverable ships (SVG/PNG/PDF/…) and
proving each chosen backend actually produces them correctly.
Out (see other skills): diagnosing failed renders → `arch-render-diagnostics`;
font/contrast/legibility review → `arch-accessible-diagrams`; embedding into
docs builds → `arch-diagram-docs-integration`.

## Workflow
1. **Map format to medium — the default contract:**
   - *SVG*: web docs and Markdown hosts — scalable, small, text-searchable,
     diffable; the default for repo documentation;
   - *PNG*: chat, tickets, email, anything that rasterizes anyway — pick a
     resolution (2× scale) sized for the largest placement;
   - *PDF*: print and formal documents — check page fit and font embedding;
   - *EPS/SVG* for vector import into slide tools.
   Choose per target viewer from the acceptance criteria (see
   `arch-acceptance-criteria`), not per renderer convenience.
2. **Verify per backend — the skill's core rule.** "The tool supports PDF"
   is a claim about one backend × one format. For each (tool, format) pair
   actually used, render a representative diagram and check: file exists,
   nonempty, opens in the real viewer, text is text (SVG/PDF) not curves
   where searchability matters, and colors survive (see
   `arch-validate-syntax-rendering`).
3. **Check known format traps:**
   - SVG with external font references renders wrong on hosts lacking them
     (see `arch-reproducible-rendering` font pinning);
   - transparent-background SVG/PNG vanishes on dark viewers — set a
     background (see `arch-mermaid-rendering`);
   - PlantUML PDF needs no extra deps but PNG of large diagrams needs memory
     flags (`-DPLANTUML_LIMIT_SIZE`);
   - Kroki returns some formats only for some languages — the smoke matrix
     is per pair (see `arch-kroki-renderer`).
4. **Fix one canonical raster scale** (e.g., PNG at 2× logical size) so
   exports are consistent across the set; record the parameters with the
   format decision (see `arch-acceptance-criteria`).
5. **Ship source + render together**: the editable source remains the
   artifact of record; exports are build products named to match (see
   `arch-diagram-source-control`).
6. **Verify**: the format matrix (tool × format × status) is filled for every
   pair in the deliverable; every "supported" cell has a rendered example
   file behind it.

## Format matrix template

| Tool | SVG | PNG | PDF | Notes |
|---|---|---|---|---|
| mermaid-cli | ✅ | ✅ 2× | ✅ | set `-b white` |
| plantuml | ✅ | ✅ | ✅ | PNG size limit flag |
| umlet (Kroki) | ✅ | ✅ | — | no PDF via Kroki |
| d2 | ✅ | ✅ | ✅ | dagre layout |

## Rules
- Never assume universal format support from a tool's homepage claim (step
  2); unverified cells stay marked `unverified`.
- Never ship only raster for diagrams whose source is text — keep source
  and a scalable form (step 5).
- Never mix export scales within one deliverable set (step 4).
- Never let format choice silently change legibility; that is
  `arch-accessible-diagrams` territory and gets checked there.

## Done when
- Every deliverable names its formats with medium justification.
- The tool × format matrix is filled, with rendered proof per claimed cell.
- Canonical raster scale and background settings are recorded.
- Sources ship alongside every export.
