---
name: python-api-integration
description: Use when consuming external APIs. Covers HTTP client fundamentals (sessions, timeouts, connection pooling), authentication, retries with backoff, pagination, rate limiting, webhook receipt. Not for designing your own API (see python-api-development), message queues (see python-messaging-and-events).
---

# Python API Integration

## Scope
In: HTTP client setup (sessions, timeouts, pooling), upstream auth, retry/backoff policy, pagination handling, client-side rate limiting, webhook receipt.
Out (see other skills): designing your own API → python-api-development; queues and event logs → python-messaging-and-events; where credentials live → python-configuration-management; async primitives → python-async-programming.

## Workflow
1. **One configured client per upstream service** — `httpx.Client(base_url=…, headers=…, timeout=httpx.Timeout(connect=3, read=10))` built once (pool lives inside it). Bare `httpx.get(...)` calls scattered through the code are the bug report.
2. **Retry only what is safe**: idempotent methods (GET/PUT/DELETE) or POSTs carrying an idempotency key. Retry connection errors and 429/502/503/504 with exponential backoff + jitter (tenacity), honor `Retry-After`, and cap total elapsed time so no caller hangs forever.
3. **Be a good citizen and protect yourself**: a client-side token-bucket limiter sized to the documented quota; on 429 shrink the bucket and back off; a circuit breaker (open after N consecutive failures, half-open probes) so a down upstream cannot pile up your threads.
4. **Auth from settings** (see python-configuration-management). Token flows (e.g. OAuth client-credentials) cache the token, refresh proactively before expiry, and single-flight the refresh so concurrent calls don't stampede the token endpoint.
5. **Wrap pagination in a generator** that yields items — callers never see pages, and the loop-exit logic can't be forgotten. Every generator takes a `max_items` or deadline bound.
6. **Webhook receipt order is sacred**: read the raw body bytes → verify the HMAC signature → dedupe on delivery id (store seen ids with TTL) → enqueue work and answer 2xx fast (see python-background-jobs). Never parse-then-verify; reject timestamps outside the replay window.
7. **Verify**: integration tests against recorded fixtures (respx/vcr — see python-integration-testing) plus one sandbox smoke per upstream; retry and pagination helpers unit-tested with a fake clock.

## Client construction
```python
retry = Retrying(stop=stop_after_attempt(4),
                 wait=wait_exponential_jitter(initial=0.2, max=4),
                 retry=retry_if_exception_type((httpx.TransportError, RetryableStatus)))

def make_client(settings: Settings) -> httpx.Client:
    return httpx.Client(base_url=settings.acme_url, timeout=httpx.Timeout(3, read=10),
                        headers={"Authorization": f"Bearer {settings.acme_token}"})
```

## Pagination generator
```python
def iter_orders(client: httpx.Client, *, max_items: int = 10_000):
    cursor, n = None, 0
    while True:
        page = client.get("/orders", params={"cursor": cursor}).raise_for_status().json()
        for item in page["data"]:
            yield item
            if (n := n + 1) >= max_items: return
        if not page.get("next_cursor"): return
        cursor = page["next_cursor"]
```

## Webhook receipt
```python
raw = request.content                                   # bytes first, always
if not hmac.compare_digest(hmac_sha256(secret, raw), request.headers["x-sig"]):
    return Response(status_code=403)
if seen.get(f"wh:{body['id']}"): return Response(status_code=200)  # dedupe, TTL store
queue.put(body); return Response(status_code=202)
```

## Rules
- Every upstream has one configured client with both timeouts set; no bare module-level calls.
- No retries on non-idempotent POSTs without an idempotency key.
- Webhook handlers verify signature before parsing; dedupe before enqueueing.
- No unbounded pagination loops — `max_items` or deadline required.
- Credentials come from settings/environment (see python-application-security), never code.

## Done when
- Each upstream client carries timeouts, bounded retries, rate limit, and breaker behavior.
- Pagination is a tested generator; retry logic proven with a fake clock.
- Webhook signature + dedupe + replay-window tests pass; handlers answer fast and defer work.
- Fixture-backed integration tests cover every consumed endpoint in use.
