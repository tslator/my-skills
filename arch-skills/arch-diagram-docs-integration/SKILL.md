---
name: arch-diagram-docs-integration
description: Use when embedding diagrams into Markdown files or documentation builds. Covers choosing source blocks versus rendered artifacts, captions, source links, and accessible alternatives. Not for accessibility criteria (see arch-accessible-diagrams), version control policy (see arch-diagram-source-control).
---

# Integrate Diagrams into Documentation

## Scope
In: placing finished diagrams into Markdown docs, wikis, or generated sites
so they render reliably and stay connected to their sources.
Out (see other skills): accessibility criteria of the diagram itself →
`arch-accessible-diagrams`; repo/versioning policy →
`arch-diagram-source-control`; host parse failures →
`arch-mermaid-host-compatibility`.

## Workflow
1. **Choose embedding mode per diagram — the core decision:**
   - *source block* (```mermaid fenced block): host renders it natively —
     zero build step, source always in sync; costs: host renderer version
     lag and no format control (see `arch-mermaid-host-compatibility`);
   - *rendered artifact* (`![...](diagrams/billing.svg)`): full control of
     output, works on any host, needs a render step and freshness discipline;
   - *hybrid*: rendered image with the source file linked below — the
     default for docs sites with a build pipeline.
   Decide by the host's capability and the diagram's importance, and keep
   the choice consistent per document set (see `arch-acceptance-criteria`).
2. **Layout the file tree so links survive moves**: sources in `docs/diagrams/`
   (or beside their doc), renders in a predictable path (`dist/` or
   co-located `.svg`), relative links only. One source file per diagram;
   names match captions (see `arch-diagram-source-control`).
3. **Caption every embed.** Markdown image title or a caption line below:
   viewpoint + takeaway (see `arch-accessible-diagrams` step 6), plus alt
   text on the image itself.
4. **Link the source.** Every rendered artifact gets a "source" link to the
   `.mmd`/`.puml`/`.d2` file (repo permalink with commit when stability
   matters) so reviewers can diff and fix rather than screenshot (see
   `arch-diagram-source-control`).
5. **Keep text alternatives for key diagrams**: for the diagrams that carry
   decisions, add the short textual summary or the source block below the
   image so screen readers and search index the content (see
   `arch-accessible-diagrams`).
6. **Wire freshness into the docs build**: the build renders sources and
   fails on render errors (see `arch-render-automation`), so a broken
   diagram never ships inside green docs; stale committed SVGs are replaced
   by build output where the pipeline exists.
7. **Verify**: links resolve in the built site (link checker), images render
   on the target host (both themes), captions and alt text present, and the
   source link points at the file that produced the image.

## Embed pattern (hybrid default)

```markdown
![Container view of the billing system — all writes flow through Orders API](
  ../dist/billing.svg "Billing — container view")

*Source: [billing.puml](../diagrams/billing.puml) · rendered 2026-11-28*
```

## Rules
- Never embed a rendered image with no source link (step 4).
- Never use source blocks on a host whose renderer you have not verified
  (step 1, see `arch-mermaid-host-compatibility`).
- Never ship a diagram without alt text and caption (step 3).
- Never hand-copy images into docs; they come from the render pipeline (see
  `arch-render-automation`).

## Done when
- Embedding mode is chosen per set with stated reasons.
- Every embed: alt text, caption with takeaway, working source link.
- Docs build renders sources and fails on render errors.
- Link check and both-theme visual pass complete.
