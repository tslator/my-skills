---
name: python-api-development
description: Use when designing and implementing HTTP APIs. Covers contract design, request/response payload schemas, status codes, error envelopes, versioning, OpenAPI. Not for server-side pages and sessions (see python-web-applications), consuming external APIs (see python-api-integration), authentication policy (see python-application-security).
---

# Python API Development

## Scope
In: HTTP API contract design, payload schemas, status-code policy, error envelope, versioning, OpenAPI generation and guarding.
Out (see other skills): pages/sessions/middleware → python-web-applications; acting as a client → python-api-integration; authn/authz policy → python-application-security; codec quirks → python-data-serialization.

## Workflow
1. **Contract first.** The OpenAPI spec (or the pydantic models that generate it) is reviewed before handlers are written — it is the artifact consumers pin against. When generating from code (FastAPI), treat the spec diff as a breaking-change signal: run `oasdiff` (or equivalent) in CI.
2. **Model resources, not tables.** Plural nouns, hierarchy ≤ 2 levels; non-CRUD actions are verbs on sub-resources (`POST /orders/{id}/cancel`). Collections are always paginated (cursor preferred, stable order) and filterable.
3. **Typed payloads everywhere.** Pydantic model per request and response body; inputs use `extra="forbid"` so typos fail loudly; handlers declare `response_model`; no raw dicts cross the boundary. Side-effecting `POST`s accept an `Idempotency-Key` header.
4. **Choose status codes precisely** (table below). Pick 400 *or* 422 for schema rejections — one policy, applied consistently. `429` carries `Retry-After`.
5. **One error envelope, fleet-wide** (below). The machine-readable `code` is part of the contract: snake_case, registered, immutable once shipped; `message` is for humans; stack traces never leave the process (see python-error-handling).
6. **Version in the URL** (`/v1/`) by default — visible, routable, proxy-friendly. Additive changes (new optional field, new endpoint) do not bump; any breaking change ships as a new version while the old one gets `Deprecation`/`Sunset` headers and a documented overlap window.
7. **Publish and test the contract**: OpenAPI per version with examples for every error status; contract tests replay the spec against the running app (schemathesis — see python-integration-testing).
8. **Verify**: contract tests green; oasdiff shows no unplanned breaking changes; an envelope-shape test passes against every endpoint.

## Status codes
| Situation | Code |
|---|---|
| Created | 201 + `Location` |
| Validation failure (input) | 400 or 422 — pick one policy |
| Unauthenticated / forbidden | 401 / 403 |
| Unknown resource | 404 (also for unauthorized-by-design hides) |
| State conflict (already cancelled…) | 409 |
| Rate limited | 429 + `Retry-After` |

## Error envelope
```json
{"error": {"code": "order_already_cancelled",
           "message": "This order was cancelled on 2026-11-14.",
           "details": [{"field": "state", "reason": "cancelled"}],
           "request_id": "req_8f2c"}}
```

## Deprecating a version
```
Deprecation: true
Sunset: Tue, 01 Jun 2027 00:00:00 GMT
Link: <https://docs.example.com/v2-migration>; rel="sunset"
```

## Pagination shape
```python
class Page[T](BaseModel):
    items: list[T]
    next_cursor: str | None      # opaque, encodes stable sort key
# GET /orders?limit=50&cursor=eyJpZCI6MTAwfQ  → 400 on malformed cursor
```

## Rules
- No endpoint ships without documented schemas for every status it can return.
- Inputs forbid unknown fields; responses are modeled, never free-form dicts.
- One error envelope; shipped error codes are immutable.
- Breaking changes only via new version; superseded versions carry deprecation headers.
- Every collection endpoint paginates.

## Done when
- OpenAPI published per version; CI diff-check shows no unplanned breaking changes.
- Every endpoint has typed request/response models with `extra="forbid"` on input.
- The envelope test and contract (spec-replay) tests pass fleet-wide.
- Idempotency keys honored on side-effecting POSTs; deprecation headers live where due.
