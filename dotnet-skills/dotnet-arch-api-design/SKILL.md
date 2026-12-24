---
name: dotnet-arch-api-design
description: Use when designing or reviewing HTTP API contracts in .NET. Covers resource modeling, versioning, ProblemDetails, pagination, idempotency, and OpenAPI. Not for ASP.NET Core host pipeline mechanics (see dotnet-web-pipeline-middleware-routing).
---

# HTTP API Design

## Scope
In: stable HTTP contracts, resource semantics, compatibility, and client-facing behavior.
Out (see other skills): ASP.NET Core host pipeline and middleware implementation → dotnet-web-pipeline-middleware-routing.

## Workflow
1. **Identify consumers and constraints.** Determine client types, trust boundaries, compatibility requirements, latency needs, and whether HTTP is the right interaction model.
2. **Model the contract.** Define resource or operation semantics, request/response DTOs, status codes, validation behavior, and error representation before choosing endpoint syntax.
3. **Make collections safe.** Specify filtering, stable ordering, pagination, and limits; do not expose unbounded database collections.
4. **Plan change over time.** Choose a versioning policy only when compatibility needs justify it; define deprecation and additive-change rules.
5. **Document and test.** Generate or update OpenAPI descriptions, verify response/error schemas, and test compatibility for important consumers.

## Contract decisions
- Prefer resource-oriented URLs and standard HTTP semantics where they clarify the domain; use operation-style endpoints when the action does not map naturally to resource state.
- Return meaningful status codes and consistent error bodies. Use `ProblemDetails` for API errors where appropriate; never return a success code with an error-shaped body.
- Use dedicated request and response DTOs rather than exposing persistence entities.
- Choose pagination that fits data size and ordering requirements. Offset pagination is simple; keyset pagination avoids increasingly expensive offsets for large ordered sets.
- Use idempotency keys for operations where clients may retry a request that could otherwise cause duplicate side effects.
- Use ETags or another explicit concurrency mechanism when clients need safe conditional updates.
- Version only when client compatibility cannot be managed through compatible additive evolution; document the selected strategy.

## OpenAPI and errors
- Describe required inputs, constraints, status codes, authentication requirements, and response schemas.
- Use a stable machine-readable error code when clients must branch; human-readable detail may change.
- Do not leak stack traces, SQL, internal exception messages, or secrets in API responses.
- Ensure generated OpenAPI reflects actual endpoint behavior, including authentication and validation.
- Treat OpenAPI changes as contract changes; review them alongside implementation and compatibility tests.
- Validate input at the boundary and return field-level errors in a consistent, documented format.
- Distinguish authentication failures from authorization failures and avoid disclosing whether protected resources exist when that matters.
- Set request-size and execution limits for operations that accept large payloads or expensive filters.
- Define whether timestamps are UTC and how money, decimals, and identifiers are represented on the wire.
- Avoid leaking internal persistence keys or implementation-specific exception types into a public contract.
- For long-running work, return an explicit accepted-operation resource or other documented polling mechanism rather than holding the request open indefinitely.

## Rules
- Never expose database entities directly as public request or response contracts.
- Never return an unbounded collection from a list endpoint.
- Never make a breaking contract change without a versioning or migration plan.
- Never encode successful processing with an error status hidden in the response body.
- Never treat CORS as authentication or authorization.

## Done when
- Consumers, compatibility needs, and transport assumptions are explicit.
- DTOs, status codes, error shape, and collection limits are specified.
- Retry-sensitive operations define idempotency behavior.
- OpenAPI and compatibility checks match the actual API.
- Security and error details are appropriate for an untrusted client.

## Sources
- [Create web APIs with ASP.NET Core](https://learn.microsoft.com/en-us/aspnet/core/web-api/?view=aspnetcore-10.0)
- [Handle errors in ASP.NET Core APIs](https://learn.microsoft.com/en-us/aspnet/core/fundamentals/error-handling-api?view=aspnetcore-10.0)
- [OpenAPI support in ASP.NET Core](https://learn.microsoft.com/en-us/aspnet/core/fundamentals/openapi/overview?view=aspnetcore-10.0)

Last verified: ASP.NET Core 10 / .NET 10, 2026-12-23.
