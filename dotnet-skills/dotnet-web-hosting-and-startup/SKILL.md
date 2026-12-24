---
name: dotnet-web-hosting-and-startup
description: Use when creating or restructuring ASP.NET Core host startup and lifecycle. Covers WebApplicationBuilder, environments, service setup, graceful shutdown, and forwarded headers. Not for request middleware ordering (see dotnet-web-pipeline-middleware-routing).
---

# ASP.NET Core Hosting and Startup

## Scope
In: host construction, service registration boundaries, server configuration, environment, and shutdown.
Out (see other skills): request middleware ordering and endpoint routing → dotnet-web-pipeline-middleware-routing.

## Workflow
1. **Inspect the target.** Check the ASP.NET Core version, hosting model, target framework, environment configuration, and existing `Program.cs` conventions.
2. **Build the host once.** Use the project's supported `WebApplication.CreateBuilder` setup; register services before `Build`, then configure the request pipeline.
3. **Separate host concerns.** Keep configuration, service registration, and pipeline wiring identifiable; extract focused extension methods only when they improve navigation.
4. **Configure deployment boundaries.** Confirm Kestrel/reverse-proxy behavior, forwarded-header trust, HTTPS, ports, and environment variables for the actual hosting environment.
5. **Plan shutdown.** Ensure hosted work observes cancellation and has a bounded graceful-shutdown policy.
6. **Verify.** Start the app in the intended environment, exercise health and startup validation, and confirm shutdown completes within the deployment grace period.

## Host configuration
- `WebApplicationBuilder` provides the modern ASP.NET Core hosting model; use `Host.CreateApplicationBuilder` for non-web hosted applications.
- Register services on `builder.Services`; construct the app with `builder.Build()` after registration is complete.
- Environment-specific configuration should come from providers and deployment settings, not scattered environment checks throughout business logic.
- Validate required options and registrations at startup where supported so bad configuration fails before serving requests.
- Use `IHostApplicationLifetime` or cancellation tokens for coordinated startup/shutdown signals; avoid long-running blocking work in startup.
- Keep secrets out of committed settings and log output.

## Proxies and lifecycle
- When hosted behind a trusted reverse proxy, configure forwarded headers before middleware that depends on the original scheme or client address.
- Trust forwarded headers only from configured known proxies/networks; do not accept arbitrary client-supplied forwarding values.
- Configure Kestrel limits and exposed endpoints based on the hosting platform's ingress model.
- Hosted services should stop cooperatively and bound cleanup to the platform's termination window.
- Avoid doing schema migrations as an incidental side effect of every application instance starting.
- Define readiness separately from liveness when dependencies affect whether the app can serve useful traffic.
- Make health checks report dependency state without triggering expensive work on every probe.
- Avoid logging full configuration objects; they may contain connection strings or other secrets.
- Keep operational endpoints protected or network-restricted according to their information sensitivity.
- Make startup logs identify the environment and application version without printing secret configuration.
- Keep platform-specific host settings in deployment configuration instead of branching application behavior unnecessarily.

## Rules
- Never call `Build` more than once to resolve application services during registration.
- Never trust forwarded headers from arbitrary sources.
- Never hard-code production endpoints, credentials, or environment-specific secret values into startup code.
- Never make application startup depend on slow, unbounded external work without an explicit readiness strategy.
- Keep host construction and request-pipeline configuration separate enough that their order can be reviewed.

## Done when
- Target framework, hosting model, and runtime environment are explicit.
- Services are registered before the single host build.
- Proxy, endpoint, and shutdown behavior match deployment assumptions.
- Startup validation catches required configuration errors early.
- The app starts and shuts down cleanly in a representative host environment.

## Sources
- [WebApplication and WebApplicationBuilder](https://learn.microsoft.com/en-us/aspnet/core/fundamentals/minimal-apis/webapplication?view=aspnetcore-10.0)
- [.NET Generic Host in ASP.NET Core](https://learn.microsoft.com/en-us/aspnet/core/fundamentals/host/generic-host?view=aspnetcore-10.0)
- [ASP.NET Core fundamentals overview](https://learn.microsoft.com/en-us/aspnet/core/fundamentals/?view=aspnetcore-10.0)

Last verified: ASP.NET Core 10 / .NET 10, 2026-12-23.
