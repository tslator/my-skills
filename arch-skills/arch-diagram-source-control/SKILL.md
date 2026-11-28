---
name: arch-diagram-source-control
description: Use when putting diagram sources, configuration, and assets in version control. Covers reviewing semantic changes separately from generated-image and layout noise. Not for CI render automation (see arch-render-automation), documentation embedding (see arch-diagram-docs-integration).
---

# Version and Review Diagram Source

## Scope
In: repository policy for diagram artifacts — what is source, what is build
output, and how diagram diffs get reviewed as semantic changes.
Out (see other skills): CI rendering and regression jobs →
`arch-render-automation`; embedding in docs →
`arch-diagram-docs-integration`; environment pinning →
`arch-reproducible-rendering`.

## Workflow
1. **Declare the source of truth per format and commit it:**
   - text sources (`.mmd`, `.puml`, `.d2`, `.dot`) — plain text, diff
     beautifully: always committed;
   - `.uxf` (UMLet) — committed, uncompressed where possible (see
     `arch-umlet-authoring`);
   - `.drawio` — committed uncompressed/XML (see `arch-diagrams-net`);
   - `.excalidraw` / `.excalidraw.png` — committed (see `arch-excalidraw`);
   - rendered `.svg/.png/.pdf` — build products: either gitignored (built by
     CI, preferred when a pipeline exists) or committed *only* if the
     consumer needs them in-tree, and then always regenerated together.
2. **Separate semantic diff from layout noise.** Text tools diff meaning
   natively. For XML-based editors, add diff drivers (git `textconv`) that
   strip coordinates/ids so a review shows "added edge A→B", not 400 lines
   of reflowed XML. Reviewers read the semantic diff; noise is suppressed,
   never ignored-by-default (step 1 formats make this tractable).
3. **Commit source + render together** when renders are tracked: one commit
   contains both, or a CI check fails on drift (committed SVG older than its
   source). Silent skew is how stale diagrams outlive refactors (see
   `arch-render-automation` for the drift check).
4. **Review diagrams like code.** A PR touching a diagram states the
   semantic change in its description ("moved fraud check downstream of
   retry"); notation-sensitive changes get the notation owner as reviewer
   (see `arch-validate-notation-semantics`); restructured layouts say "no
   semantic change" and prove it with the relationship diff (see
   `arch-layout-routing`).
5. **Keep required assets in-tree**: vendored includes, fonts list, palette
   files, templates the sources need (see `arch-offline-rendering`,
   `arch-templates-style-libs`) — a clone must be able to re-render
   everything (see `arch-reproducible-rendering` for pins).
6. **History hygiene**: renames as renames (`git mv`), one diagram per file
   so history is per-diagram, and binary exports (if tracked) under LFS
   where available.
7. **Verify**: fresh clone → render script reproduces every tracked render;
   the diff driver shows a clean semantic diff for a sample layout-only
   change.

## Policy sketch

```gitignore
# renders are built by CI
docs/dist/*.svg
```
```gitconfig
[diff "drawio"]
    textconv = python scripts/drawio_semantic_diff.py
```

## Rules
- Never track a render without its source in the same commit (step 3).
- Never commit only exported images for a diagram (step 1).
- Never approve a diagram PR whose description cannot state the semantic
  change (step 4).
- Never let vendored assets drift out of sync with sources (step 5).

## Done when
- Every diagram's source format is committed per the table (step 1).
- Diff drivers or conventions make semantic changes visible for editor
  formats.
- Render/source drift is impossible or CI-checked.
- Fresh clone + render script reproduces all tracked renders.
