---
name: dotnet-web-pipeline-middleware-routing
description: Use when composing or debugging ASP.NET Core request middleware and endpoint routing. Covers ordering, short-circuiting, filters, and HttpContext lifetime. Not for host startup and shutdown configuration (see dotnet-web-hosting-and-startup).
Depends-on: dotnet-web-hosting-and-startup
---

# ASP.NET Core Pipeline and Routing

## Scope
In: request middleware, routing, endpoint metadata, and pipeline diagnostics.
Out (see other skills): host configuration and process lifecycle → dotnet-web-hosting-and-startup.

## Workflow
1. **Trace the pipeline.** Read registrations in order and identify which components run before routing, after endpoint selection, and after the endpoint.
2. **Place cross-cutting concerns deliberately.** Confirm exception handling, HTTPS, static files, routing, CORS, authentication, authorization, rate limiting, and endpoint execution order.
3. **Choose the correct extension point.** Use middleware for request-wide behavior, filters for endpoint/action stages, and endpoint handlers for operation-specific logic.
4. **Check request ownership.** Ensure `HttpContext`, request streams, and scoped services are not captured past request completion.
5. **Verify behavior.** Exercise matching, non-matching, short-circuit, error, and authenticated requests; inspect the effective endpoint and response headers.

## Ordering guide
- Exception handling belongs early enough to observe downstream failures.
- Forwarded-header processing must occur before middleware that needs the original scheme or client address.
- Routing must have selected endpoint metadata before components that depend on it.
- Authentication must establish the principal before authorization evaluates policies.
- CORS placement and endpoint metadata must agree with the app's routing model; verify preflight requests.
- Rate limiting should be placed and partitioned according to the protected resource and identity available at that point.
- Static-file middleware can short-circuit requests; decide whether those requests need earlier security or logging behavior.
- ASP.NET Core's minimal hosting model inserts some routing behavior automatically; add explicit routing middleware only when its position must be controlled.
- Middleware that writes a response should set appropriate cache, security, and content headers before the response starts.
- Use endpoint metadata and policy-based authorization rather than duplicating role checks in individual handlers.
- Confirm exception handling also covers failures from components placed after it, including endpoint execution.

## Middleware design
- Middleware can call the next delegate or intentionally short-circuit. Make that behavior obvious.
- Keep middleware reusable and order-independent where possible; document any required position.
- Use `IMiddleware` when scoped dependencies are needed through activation; conventional middleware is normally constructed at app startup.
- Buffering request bodies has memory and ownership costs; prefer streaming when payloads can be large.
- Do not retain `HttpContext` or request-bound objects for background work; copy the minimal values needed into an owned message.
- Handle exceptions at one deliberate boundary; custom middleware must not silently turn failures into successful responses.

## Rules
- Never assume middleware order is cosmetic.
- Never store `HttpContext` or request-scoped services in singletons or background tasks.
- Never consume a request body twice without explicit buffering and size limits.
- Never place authorization after an endpoint has already executed.
- Do not add custom middleware when a built-in middleware or a narrower filter is sufficient.

## Done when
- Each middleware has a stated responsibility and required position.
- Routing, CORS, authentication, authorization, and rate-limiting order is verified.
- Request-bound objects do not escape their lifetime.
- Short-circuit and error paths return intentional responses.
- Integration tests cover representative endpoint and pipeline behavior.

## Sources
- [ASP.NET Core middleware](https://learn.microsoft.com/en-us/aspnet/core/fundamentals/middleware?view=aspnetcore-10.0)
- [ASP.NET Core fundamentals overview](https://learn.microsoft.com/en-us/aspnet/core/fundamentals/?view=aspnetcore-10.0)
- [Test ASP.NET Core middleware](https://learn.microsoft.com/en-us/aspnet/core/test/middleware?view=aspnetcore-10.0)

Last verified: ASP.NET Core 10 / .NET 10, 2026-12-23.
