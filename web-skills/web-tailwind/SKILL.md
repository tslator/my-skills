---
name: web-tailwind
description: Use when adopting Tailwind CSS or writing Tailwind utility classes in a project. Covers v4 setup (Vite plugin and CLI), @theme design tokens, responsive and state variants, arbitrary values, custom utilities and variants, dark mode wiring, extraction policy. Not for choosing the CSS strategy (see web-styling), template engine and partial structure (see web-templating), bundler and asset-pipeline mechanics (see web-build-and-delivery).
---

# Tailwind CSS

## Scope
In: Tailwind v4 installation and build integration, design tokens via `@theme`, utility-class usage in markup, variants, arbitrary values, `@utility`/`@custom-variant` extensions, dark mode, extraction policy for repeated class strings.
Out (see other skills): utility-vs-component strategy choice and general CSS architecture → web-styling; template engine choice and partial structure → web-templating; bundler choice, cache busting, CDN policy → web-build-and-delivery; contrast and focus-visibility floor → web-frontend-practices.

## Workflow
1. **Confirm the strategy is recorded.** Tailwind is the utility-first row of the web-styling strategy table; the project README must name it before the first Tailwind class is written.
2. **Install v4 with the right integration** (Setup below).
   - Bundler present (Vite): use the first-party `@tailwindcss/vite` plugin, not PostCSS.
   - No bundler: use `@tailwindcss/cli` with `--watch` in dev.
   - v4 needs no `tailwind.config.js`, no `content` list, and no PostCSS config; configuration lives in CSS.
3. **Define the token layer in `@theme`** before styling pages (Token layer below). This replaces the hand-written `:root` custom-property layer from web-styling — Tailwind exposes every `@theme` variable as a CSS custom property automatically.
4. **Style markup with utilities**; express responsive/state behavior as variants (Variants below). Content detection is automatic; add `@source` only when classes live where Tailwind cannot see them (vendored UI package, templates outside the project root).
5. **Extract repeated patterns in promotion order**: template partial/component first, then `@utility`, `@apply` only as last resort (Extraction policy below).
6. **Wire dark mode only when selected**: the default `dark:` variant follows
   `prefers-color-scheme`; add the `@custom-variant` override only when the project
   needs a manual toggle. Otherwise record a light-only scope.
7. **Verify**: run the build; grep markup for bracketed arbitrary values that repeat
   (`-\[` pattern) and promote them to tokens; resize 320 px → desktop; for every
   supported theme, check the theme-sensitive surfaces. If dark mode is selected,
   verify the relevant `dark:` behavior rather than requiring a counterpart on
   every utility.

## Setup
```bash
# Vite (preferred whenever a bundler exists)
npm install tailwindcss @tailwindcss/vite
```
```ts
// vite.config.ts
import tailwindcss from "@tailwindcss/vite";
export default defineConfig({ plugins: [tailwindcss()] });
```
```bash
# No bundler: Tailwind CLI
npm install tailwindcss @tailwindcss/cli
npx @tailwindcss/cli -i src/input.css -o static/app.css --watch
```
```css
/* src/input.css — the single Tailwind entry point */
@import "tailwindcss";
/* only if classes live outside auto-detected sources: */
@source "../node_modules/@acmecorp/ui-lib";
```

## Token layer
```css
@theme {
  --color-bg: #ffffff;
  --color-fg: #1a1a1a;
  --color-accent: oklch(52% 0.11 163);
  --font-display: "Satoshi", system-ui, sans-serif;
  --breakpoint-3xl: 120rem;
}
```
- Name tokens by role (`--color-accent`, `--color-danger`), never by hue; they generate role utilities (`bg-accent`, `text-danger`) that themes can remap.
- Every `@theme` variable is also usable as `var(--color-accent)` in custom CSS.
- Overriding a default scale entry (e.g. `--color-blue-500`) is for rebranding only; adding role tokens is preferred.

## Variants and arbitrary values
| Need | Syntax | Example |
|---|---|---|
| Responsive (mobile-first) | breakpoint prefix | `grid grid-cols-1 md:grid-cols-3` |
| State | pseudo-class prefix | `hover:bg-accent focus-visible:ring-2` |
| Dark | `dark:` | `bg-white dark:bg-neutral-900` |
| One-off value | square brackets | `top-[117px]`, `w-[calc(100%-2rem)]` |
| Custom selector | arbitrary variant | `[&.is-dragging]:cursor-grabbing` |
| Combined conditions | stacked prefixes | `dark:md:hover:bg-accent` |

An arbitrary value is a one-off: if the same bracketed value appears twice, promote it to an `@theme` token or an `@utility`.

## Extraction policy
1. **Template partial or component** — first choice for anything larger than one element (pairs with web-templating).
2. **`@utility`** — single-element patterns that must still accept variants:
```css
@utility tab-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(16rem, 1fr));
}
```
3. **`@apply`** — avoid. Allowed only in stylesheets that cannot import the theme (scoped `<style>` blocks, CSS modules), and even there prefer `var(--color-*)` directly or the `@reference` directive.

## Dark mode
```css
@custom-variant dark (&:where(.dark, .dark *));
```
Toggle `class="dark"` on `<html>` from a button or stored preference; without this override, `dark:` already follows `prefers-color-scheme` and no JS is needed.

## Rules
- Never mix Tailwind classes with ad-hoc `style=""` attributes or a parallel component stylesheet for the same concern (web-styling's no-mixing rule applies).
- Never create or keep a `tailwind.config.js` in a fresh v4 project; all configuration lives in CSS (`@theme`, `@custom-variant`, `@utility`).
- Never `@apply` a multi-element pattern; extract a partial or component instead.
- Never use a raw palette utility or bracketed hex where a role token exists or should be added.
- If dark mode is selected, each theme-sensitive surface has a tested dark
  behavior; static classes and unchanged values do not need mechanical `dark:`
  counterparts. Light-only projects mark this gate not applicable.
- Keep class order consistent in markup: layout → spacing → typography → color → state variants.

## Done when
- The build runs through the v4 Vite plugin or CLI, and the entry stylesheet is one `@import "tailwindcss";` plus the `@theme` block.
- No `tailwind.config.js`, no PostCSS config, and no duplicated `:root` token layer exists anywhere.
- Every class pattern repeated 3+ times is a partial, component, or `@utility`; no `@apply` block styles a multi-element pattern.
- Pages reflow from 320 px to desktop with mobile-first breakpoints. Every
  supported theme is tested; a selected dark theme covers every theme-sensitive
  surface, while a light-only project records dark-mode verification as not
  applicable.
