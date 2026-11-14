---
name: python-web-scraping
description: Use when extracting and processing web content responsibly. Covers robots/terms-of-service respect, rate limiting, parser selection (BeautifulSoup/lxml), dynamic content with Playwright. Not for documented public APIs (see python-api-integration), streaming protocols (see python-real-time-communication).
---

# Python Web Scraping

## Scope
In: robots/ToS compliance, polite rate limiting and identification, parser selection, Playwright for dynamic content, extraction pipeline design, layout-change resilience.
Out (see other skills): documented APIs exist → python-api-integration; streaming protocols → python-real-time-communication; output formats → python-data-serialization; scheduling big crawls → python-background-jobs.

## Workflow
1. **API first.** If the site offers an API or RSS, use it and hand off (see python-api-integration). Scraping is the fallback, not the reflex.
2. **Clear the etiquette gate before the first request:** fetch and honor `robots.txt` (`urllib.robotparser` — Disallow and Crawl-delay for your UA); read the ToS — explicit no-scraping clauses stop the project absent explicit permission; send an honest User-Agent with a contact address; touch only public pages you are allowed to access.
3. **Be polite in code, not intention:** ≥1–2 s between requests per domain (more if Crawl-delay says so), max 2–4 concurrent per domain, exponential backoff on 429/503, conditional GETs (ETag/Last-Modified) so unchanged pages cost nothing, off-peak scheduling.
4. **Pick the parser by page:** `httpx` + `selectolax`/`lxml` for static pages (fast, strict); BeautifulSoup when HTML is broken or selector readability wins; **Playwright only for JS-rendered content** — it costs 10–100×; wait on selectors, never sleeps. Before automating a browser, check whether the page calls an internal JSON endpoint — that is usually the better scrape.
5. **One adapter module per site:** selectors in one place, extraction into a pydantic model at the boundary, every field validated (present, typed, plausible range). A layout change must surface as validation failures, never as silent garbage. Persist the raw HTML next to extracted data — re-parse without re-fetching. Identify records by a stable natural key.
6. **Expect failure:** per-record error log (url, reason) while the batch continues; dedupe on the natural key; incremental runs via conditional GETs or listing diffs.
7. **Verify**: parser unit tests run on committed HTML fixtures (fetched once); a slow/nightly contract test hits the live site; validation-failure rate is monitored as the breakage alarm.

## Site adapter pattern
```python
# scrapers/acme_products.py — all site knowledge lives here
SEL = {"name": "h1.product-title", "price": "span.price[data-cents]"}

class Product(BaseModel):
    url: HttpUrl; name: str; price_cents: int
    @field_validator("price_cents")
    def sane(cls, v): assert 0 < v < 10_000_000, v; return v

def parse(html: str, url: str) -> list[Product]: ...   # lxml/selectolax selectors
```
```python
def test_acme_layout():                                  # fixture, not live site
    products = parse(FIXTURE.read_text(), URL)
    assert products[0].price_cents == 4999
```

## Politeness gate (record the answers)
- robots.txt allows the path for our UA? crawl-delay?
- ToS clause on automated access?
- API/RSS alternative exists?
- Honest UA + contact set? per-domain limiter configured?

## Playwright only when the DOM is rendered client-side
```python
page = await browser.new_page(user_agent=HONEST_UA)
await page.goto(url, wait_until="domcontentloaded")
await page.wait_for_selector("div.products")     # wait on state, never sleep(N)
html = await page.content()
```

## Rules
- No scraping against robots.txt Disallow or an explicit ToS ban without recorded approval.
- Honest User-Agent with contact on every request; rate limiting enforced in code.
- Raw responses always persisted; extraction only through the site adapter's typed model.
- No `sleep()` in place of selector waits; Playwright only after static options fail.
- No auth-gated or paywalled scraping without explicit permission.

## Done when
- Etiquette gate answers recorded for every target site.
- Per-domain limiter, backoff, and conditional GETs implemented and tested.
- Each site has an adapter with a typed model and fixture-based parser tests.
- Raw storage on; validation-failure alerting wired as the breakage signal.
