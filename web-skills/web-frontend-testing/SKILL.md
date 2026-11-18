---
name: web-frontend-testing
description: Use when testing dynamic web UIs end to end. Covers Playwright flows, asserting htmx swaps and indicators, accessibility audits, screenshot regression. Not for template unit tests (see web-templating), security review (see web-frontend-security).
---

# Frontend Testing

## Scope
In: end-to-end browser flows for dynamic pages, htmx swap/indicator/out-of-band assertions, axe accessibility audits, screenshot regression, deterministic waiting strategy.
Out (see other skills): template unit tests → web-templating; XSS/CSRF review of swap targets and headers → web-frontend-security; htmx attribute semantics → web-htmx; defining the accessibility floor → web-frontend-practices; client state island design → web-alpine-js; SSE/WebSocket transport behavior → web-realtime-updates.

## Workflow
1. **Test user journeys, not DOM internals.** One test per core workflow (browse, search, create, edit, delete); locate elements by role and label, never by CSS class or fragile xpath.
2. **Assert the swap, not the click.** After each htmx interaction, wait for the swap region's content to change — the assertion itself is the wait; fixed sleeps are banned.
3. **Cover the htmx conventions in use** (table below): fragment swap, indicator visibility, out-of-band update, 204 no-content action, 4xx error fragment.
4. **Audit accessibility per state, not per URL.** Run axe on the initial render and on every dynamic state a test reaches (modal open, error shown, empty list).
5. **Add screenshot regression only for settled visual states** — seeded data, frozen clock, animations disabled — as a guard for dark mode, empty states, and error banners.
6. **Verify**: the suite runs against the real server with real htmx (no mocked fragments), and the core form-and-link flow is exercised once with JavaScript disabled to prove the fallback (see web-frontend-practices).

## Playwright flow skeleton
```ts
test('inline edit saves via htmx', async ({ page }) => {
  await page.goto('/projects');
  const row = page.locator('#project-42');
  await row.getByRole('button', { name: 'Edit' }).click();
  await page.getByLabel('Name').fill('Renamed');
  await page.getByRole('button', { name: 'Save' }).click();
  await expect(row).toContainText('Renamed');                 // swap landed
  await expect(row.locator('.htmx-request')).toHaveCount(0);  // indicator cleared
});
```

## Asserting htmx behavior
| Convention | Assertion pattern |
|---|---|
| Fragment swap | `await expect(page.locator('#inbox')).toContainText('New row')` — wait on content |
| Request in flight | hold the response with `page.route()`, then assert the `hx-indicator` element is visible |
| Indicator cleared | `.htmx-request` count drops to 0 after the swap |
| Out-of-band update | assert the second target (row-count badge) changed in the same response |
| 204 No Content | assert no DOM change in the swap region, plus the side effect elsewhere |
| 4xx error fragment | submit invalid data, expect the error text inside the form area, form still usable |
| URL push (hx-boost / HX-Push-Url) | `await expect(page).toHaveURL(...)` after the interaction |

Deterministic indicator test — stall the response instead of racing it:
```ts
await page.route('**/projects/42', async (route) => {
  await new Promise((r) => setTimeout(r, 300));
  await route.continue();
});
await expect(page.locator('#save-spinner')).toBeVisible();
```

## Waiting rules
- Never `page.waitForTimeout(ms)`; wait on the observable result — content, visibility, URL, storage.
- For server-pushed updates (SSE/WebSocket, see web-realtime-updates) use `expect.poll` or `expect(...).toPass()` with a deadline; a push has no request to intercept.
- One `page.route()` stub per test at most, and only for third-party endpoints outside the app under test.

## Accessibility audits
```ts
import AxeBuilder from '@axe-core/playwright';
const results = await new AxeBuilder({ page }).include('main').analyze();
expect(results.violations).toEqual([]);
```
- Run on every page route and every dynamic state a test reaches: modal open, validation error visible, empty list, loading state.
- axe is the floor defined in web-frontend-practices, not the goal; keyboard operability of new interactions is scripted with `page.keyboard` (Tab/Enter/Escape) alongside.

## Screenshot regression
- Capture settled states only: `await expect(page).toHaveScreenshot('inbox.png', { animations: 'disabled' })`.
- Seed deterministic fixture data, freeze the clock, and `mask` volatile regions (timestamps, avatars) so diffs mean design changes, not noise.
- Baselines are committed to the repo and reviewed in the diff like code; never auto-update them in CI.
- Screenshots guard visual states (dark mode, empty states, error banners); they never replace functional assertions.

## Rules
- Every test runs against the real server and real htmx; never mock the swap contract — fragment correctness is web-templating's unit-test job.
- No fixed sleeps or `waitForTimeout`; every wait is a content/visibility/URL assertion with an explicit timeout.
- axe violations block merge; a suppression needs an inline justification naming the WCAG rule.
- `--update-snapshots` is a local, reviewed action; CI fails on any baseline mismatch.
- Each new htmx interaction ships with a test asserting its swap target and indicator state, not just the trigger click.

## Done when
- Core journeys pass end-to-end against the real server, including the JS-disabled pass of the form-and-link flow.
- Every htmx convention the app uses (swap, indicator, OOB, 204/4xx, URL push) has at least one assertion.
- axe reports zero violations on every page and every dynamic state; screenshot baselines are committed and reviewed.
- Three consecutive suite runs pass with zero flakes — no sleeps means no timing luck.
