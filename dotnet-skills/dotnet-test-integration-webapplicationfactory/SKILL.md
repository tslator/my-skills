---
name: dotnet-test-integration-webapplicationfactory
description: Use when testing ASP.NET Core apps through an in-process test server. Covers WebApplicationFactory setup, test host customization, authentication overrides, service replacement, and isolation. Not for choosing an overall test strategy (see dotnet-test-strategy).
Depends-on: dotnet-test-strategy
---

# ASP.NET Core Integration Testing

## Scope
In: exercising an ASP.NET Core application through its test host and HTTP client.
Out (see other skills): deciding the overall mix of test levels → dotnet-test-strategy.

## Workflow
1. **Choose the contract under test.** Pick an endpoint, middleware, serialization, authorization, or service-wiring behavior that needs an application host.
2. **Start from the real application.** Use `WebApplicationFactory<TEntryPoint>` to bootstrap the system under test; expose the entry point for tests using the target framework's supported pattern.
3. **Override only external boundaries.** Replace network services, time, or identity when the test needs isolation; keep the real pipeline and relevant application components.
4. **Set environment and configuration explicitly.** Use a test environment and known configuration values; avoid dependencies on a developer machine.
5. **Isolate state.** Share a factory only when safe; reset or uniquely scope database and external-service state between tests.
6. **Verify through HTTP.** Assert status, headers, body schema, and externally visible effects; exercise authorization and failure responses as well as success.

## Host customization
- Use a custom factory when tests need consistent service replacement, configuration, or host setup.
- Use `ConfigureWebHost` / `ConfigureTestServices` to adjust the test host after app registrations.
- Prefer replacing a true external boundary over replacing internal services that are part of the behavior being tested.
- Test authentication with a test scheme or controlled claims; do not use production credentials or depend on an external identity provider for ordinary suite runs.
- Keep background services disabled or controlled only when they are not part of the behavior under test; otherwise assert their observable effects with explicit coordination.
- If a database is part of the risk, use a relational provider with production-like semantics and a deterministic reset strategy.

## Isolation and speed
- Reuse a factory per test class or collection when application startup is expensive and the app state can be safely isolated.
- Do not share mutable test data across parallel tests without per-test isolation.
- Avoid arbitrary `Thread.Sleep` polling; wait for a defined signal or use a bounded condition helper.
- Keep assertions at the HTTP boundary when testing HTTP behavior; do not assert every internal service call.
- Record enough response context to diagnose failures without logging secrets or personal data.
- Use a unique database name or schema per test run when sharing a server process across tests.
- Ensure cleanup runs even when assertions fail; prefer disposable test fixtures and transaction rollback only when it faithfully models production behavior.
- Assert content type and relevant headers in addition to deserialized body values.
- Avoid coupling assertions to framework-generated header values unless those values are part of the contract.
- Use explicit test timeouts so a stuck request fails promptly instead of hanging the suite.

## Rules
- Never claim an in-process test proves reverse-proxy, TLS termination, container, or production network behavior.
- Never rely on test order or undeclared environment variables.
- Never replace every dependency with a mock; that can remove the integration under test.
- Never share mutable database state across concurrently running tests without isolation.
- Never expose real credentials in test configuration or captured logs.

## Done when
- The test starts the real app pipeline with only intentional boundary overrides.
- Test environment and configuration are explicit.
- Database and external state are isolated between tests.
- HTTP-level behavior is asserted for relevant success and failure paths.
- The suite is deterministic and reports actionable failures.

## Sources
- [Integration tests in ASP.NET Core](https://learn.microsoft.com/en-us/aspnet/core/test/integration-tests?view=aspnetcore-10.0)
- [Test ASP.NET Core middleware](https://learn.microsoft.com/en-us/aspnet/core/test/middleware?view=aspnetcore-10.0)
- [WebApplicationFactory API reference](https://learn.microsoft.com/en-us/dotnet/api/microsoft.aspnetcore.mvc.testing.webapplicationfactory-1?view=aspnetcore-10.0)

Last verified: ASP.NET Core 10 / .NET 10, 2026-12-23.
