---
name: python-web-applications
description: Use when building server-side web applications. Covers routing, sessions, templates and rendering, middleware, framework-level auth wiring. Not for API contract design (see python-api-development), WebSocket/streaming protocols (see python-real-time-communication), runtime environments (see python-deployment).
---

# Python Web Applications

## Scope
In: routing design, session management, template/rendering discipline, middleware ordering, framework-level auth wiring (FastAPI/Django/Flask).
Out (see other skills): payload contracts and status codes → python-api-development; WebSocket/SSE → python-real-time-communication; WSGI/ASGI runtime → python-deployment; auth policy and password hashing → python-application-security.

## Workflow
1. **Pick one framework per service.** FastAPI for new async services (pydantic-native, ASGI); Django when the batteries (admin, ORM, auth) will actually be used; Flask for small sync services.
2. **Routes stay thin:** parse input → call a service → map the result to a response. No business logic, no DB access in handlers. Group routes by resource; URLs are plural nouns.
3. **Inject everything at the framework level.** Sessions, settings, and services arrive via DI (`Depends`, Django settings/middleware) — never module-level globals. This is what makes routes testable (see python-test-fixtures-and-mocking).
4. **Sessions:** signed cookies for small payloads, Redis/DB store for larger ones (see python-nosql-and-caching). Rotate the session id on login and privilege change; set explicit expiry; CSRF-protect every state-changing route.
5. **Middleware does one thing, in a documented order** (below). Each sets typed request state (e.g. request id, user); none swallows errors (see python-error-handling).
6. **Templates:** autoescape is never disabled; every form carries the CSRF token; context processors stay cheap; conditionals that compute business rules move out of templates into views/services.
7. **Auth wiring:** authentication is middleware/dependency producing a typed user; authorization is a separate explicit layer (dependency/decorator/policy object) — not scattered `if user.role == "admin"` strings. Policy details live in python-application-security.
8. **Verify**: routes exercised with the framework test client (see python-integration-testing); middleware order pinned by a test (e.g. request-id present even on 500s).

## Thin route pattern
```python
@router.post("/orders", status_code=201)
def create_order(payload: OrderIn,
                 svc: OrderService = Depends(get_order_service),
                 user: User = Depends(require_auth)) -> OrderOut:
    return svc.create(actor=user, order=payload)   # parse → service → response
```

## Middleware order (document once, in the app)
```
security headers → request-id → authentication → authorization
→ rate limit → session → handler
```

## Explicit authorization layer
```python
def require_permission(perm: str):
    def check(user: User = Depends(current_user)) -> User:
        if perm not in user.permissions:
            raise PermissionDenied(perm)       # one auditable failure point
        return user
    return check

@router.delete("/orders/{id}")
def cancel(id: int, _: User = Depends(require_permission("orders.cancel"))): ...
```

## Session lifecycle
- New id on login and on any privilege change; old id invalidated.
- Idle expiry (e.g. 30 min) and absolute expiry (e.g. 12 h) both set.
- Cookie flags: `HttpOnly`, `Secure`, `SameSite=Lax` (or `Strict` where UX allows).

## Rules
- No business logic or data access inside route handlers.
- No module-level client/session globals — DI only.
- Autoescape is never disabled, per-template or globally.
- Session ids rotate on privilege change; every state-changing route is CSRF-protected.
- Middleware never swallows errors; ordering is documented and test-pinned.

## Done when
- Every new route is thin and gets its dependencies by injection.
- Middleware order documented in the app and covered by a test.
- Session rotation, expiry, and cookie flags configured; CSRF on all writes.
- Templates autoescaped with CSRF tokens; authn and authz are distinct layers.
