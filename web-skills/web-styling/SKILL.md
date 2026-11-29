---
name: web-styling
description: Use when structuring CSS for web UIs. Covers custom properties, flexbox/grid layout, utility-vs-component CSS, dark mode, responsive design. Not for the accessibility contrast floor (see web-frontend-practices), markup and template structure (see web-templating), Tailwind setup and utility-class mechanics (see web-tailwind).
---

# CSS Styling

## Scope
In: CSS architecture (custom properties, naming, layering), layout systems (flexbox/grid), utility-vs-component CSS policy, dark mode theming, responsive breakpoints.
Out (see other skills): contrast and focus-visibility floor → web-frontend-practices; class placement in markup → web-templating; build pipeline for CSS files → web-build-and-delivery; local dev/reload for stylesheets → web-project-setup; Tailwind installation, tokens, and utility mechanics → web-tailwind.

## Workflow
1. **Establish the token layer first.** Define every reusable value as a custom property on `:root` (colors, spacing, radii, fonts, shadows) before writing component rules; components consume tokens, never raw hex values or magic pixels.
2. **Pick the CSS strategy** (table below) for the project's size and record the choice in the project README so later sessions don't mix systems.
3. **Lay out with the right primitive.** One-dimensional distribution → flexbox; two-dimensional placement → grid; document flow (single column of blocks) → neither, just margins. Never fake grid with absolute positioning or floats.
4. **Style components, not pages.** Each UI piece (card, button, form row) gets its own scoped rule set driven by tokens; page-level CSS is only layout scaffolding.
5. **Implement dark mode only when it is a stated capability.** If selected, add it
   as a token swap, not a second stylesheet: redefine the color tokens under
   `prefers-color-scheme` (plus an optional `[data-theme="dark"]` override for a
   manual toggle). A light-only product records that scope and does not add a
   partial dark theme.
6. **Make layout responsive before typography.** Let content decide breakpoints — add one where the layout actually breaks; prefer fluid techniques (grid `auto-fit`, `clamp()`) over stacking breakpoints.
7. **Verify**: resize from 320 px to desktop without horizontal scroll or clipped
   text; verify every supported theme (including dark mode when selected) on every
   shared surface; confirm no rule hardcodes a value that exists as a token.

## Token layer
```css
:root {
  --bg: #ffffff; --fg: #1a1a1a; --accent: #0b6e4f;
  --space-1: .5rem; --space-2: 1rem; --space-3: 2rem;
  --radius: .375rem; --font-body: system-ui, sans-serif;
  --shadow: 0 1px 3px rgb(0 0 0 / .12);
}
@media (prefers-color-scheme: dark) {
  :root { --bg: #16181d; --fg: #e6e6e6; --accent: #5fd3a8; --shadow: 0 1px 3px rgb(0 0 0 / .6); }
}
/* Manual override wins over the media query: */
[data-theme="dark"] { --bg: #16181d; --fg: #e6e6e6; --accent: #5fd3a8; }
```
Name tokens by role (`--accent`, `--danger`), never by color (`--green-500`), so themes can remap without renaming.

## CSS strategy selection
| Strategy | When | Shape |
|---|---|---|
| Plain component CSS | < ~10 templates, no build step (default per web-frontend-practices) | one stylesheet, `.card { }` rules from tokens |
| Utility-first (Tailwind or hand-rolled) | design system enforced in markup, team prefers locality | classes in templates (web-templating), tokens in config; for Tailwind see web-tailwind |
| Hybrid | component CSS plus a small utility set (`.sr-only`, `.mt-2`) | utilities are the only allowed one-offs |

Never mix ad-hoc inline `style=""` with either strategy; one-off values become tokens or go away.

## Layout decision table
| Need | Use |
|---|---|
| Row of buttons, nav bar, label+input pair | `display: flex` + `gap` |
| Card gallery that reflows by width | `grid-template-columns: repeat(auto-fit, minmax(16rem, 1fr))` |
| App shell (header/sidebar/content) | named grid areas on the page root |
| Center one thing | `display: grid; place-items: center` |
| Overlap/overlay (badge on avatar) | relative parent + absolute child — the one absolute case |

## Responsive rules
- Base styles target the **smallest** screen; `min-width` media queries add complexity upward (mobile-first).
- Breakpoints exist only where content breaks, not device sizes; comment each one with what breaks: `@media (min-width: 48rem) { /* sidebar appears */ }`.
- Fluid text: `font-size: clamp(1rem, .9rem + .5vw, 1.25rem)` instead of per-breakpoint font bumps.
- Touch targets and line length (45–75ch for body text) are checked at 320 px and at max width.
- Never hide core content at a breakpoint; reflow it (see web-frontend-practices for the enhancement floor).

## Rules
- Never hardcode a color, spacing, or radius value in a component rule when a token exists; add the token instead.
- Theme support is recorded before styling. If dark mode is selected, every
  theme-sensitive surface uses tokens and ships complete; a light-only scope must
  not be presented as a partial dark mode.
- Focus styles are never removed without a visible replacement (floor owned by web-frontend-practices).
- Specificity stays flat: one class per selector; no `!important` except to defeat a third-party stylesheet, with a comment.
- Layout never uses floats or absolute positioning except intentional overlays; flex and grid own layout.
- Utility classes are allowed only under the recorded strategy; ad-hoc utility sprawl in a component-CSS project is a review reject.

## Done when
- All colors, spacing, and type sizes used by components resolve to custom properties defined in the token layer.
- If dark mode is supported, every shared surface works via token swap under
  `prefers-color-scheme` (and the manual toggle if the project has one) with no
  second stylesheet. Light-only projects mark dark-mode gates not applicable.
- Pages reflow from 320 px to desktop with no horizontal scroll, and every breakpoint carries a comment naming what breaks.
- The chosen CSS strategy is recorded in the README and no file mixes strategies.
