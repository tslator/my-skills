---
name: dotnet-dependency-injection
description: Use when registering or resolving services in a .NET dependency injection container. Covers composition roots, constructor injection, lifetimes, scopes, and disposal. Not for binding and validating configuration options (see dotnet-options-configuration).
---

# .NET Dependency Injection

## Scope
In: application composition with the built-in .NET service container and lifetime-safe resolution.
Out (see other skills): typed configuration binding and options validation → dotnet-options-configuration.

## Workflow
1. **Keep composition at the boundary.** Register services during application setup or in a focused module registration method; keep resolution out of domain and application logic.
2. **Prefer constructor injection.** Declare required collaborators in constructors so dependencies and object invariants are visible.
3. **Choose a lifetime from ownership.** Decide whether an instance is per operation, per scope, or shared for the host lifetime; verify that dependencies do not outlive their owners.
4. **Create scopes for background work.** A hosted singleton that needs scoped services must create and dispose an explicit scope per unit of work.
5. **Check disposal responsibility.** Know whether the container or caller creates and disposes each disposable service.
6. **Verify.** Enable scope validation in development/tests where appropriate, build the provider once at the host boundary, and exercise the relevant startup path.

## Lifetime guide
| Lifetime | Typical use | Main risk |
|---|---|---|
| Transient | Lightweight, stateless service created per resolution | Excess allocation or multiple instances where shared state was expected |
| Scoped | Unit-of-work services such as request-scoped data access | Captured by a singleton or resolved from the root provider |
| Singleton | Thread-safe service shared for the host lifetime | Mutable shared state, captive scoped dependency, or incorrect disposal |

- Treat lifetimes as ownership and concurrency choices, not merely performance knobs.
- A singleton must be thread-safe if calls can overlap.
- Do not inject a scoped service into a singleton. If the singleton initiates independent work, create a scope with `IServiceScopeFactory`.
- Register implementations with the simplest built-in container mechanism that meets the need. Add a third-party container only for a demonstrated capability gap.

## Composition patterns
- Prefer constructor injection for required dependencies and method parameters for operation-specific inputs.
- Keep registration extension methods cohesive by feature or module; avoid one enormous registration file.
- Use factories when object creation itself requires runtime choices or explicit ownership.
- Avoid injecting `IServiceProvider` into ordinary services; it hides dependencies and turns service resolution into service location.
- Do not call `BuildServiceProvider` during registration to resolve services; this can create duplicate singleton instances and inconsistent scopes.
- Use keyed services or `IEnumerable<T>` only when the caller genuinely selects or iterates among implementations.
- Register disposable objects with clear container ownership; avoid returning a container-owned disposable to code that will dispose it independently.
- Prefer validating registrations at startup or in focused tests over discovering missing services on a production request.

## Rules
- Never register a request-scoped or unit-of-work service as a singleton.
- Never resolve scoped services from the root provider.
- Never retain a scope or a scoped service after its owning operation ends.
- Never hide required dependencies behind service locator patterns.
- Do not build a second service provider in the application's registration path.

## Done when
- The composition root is identifiable and registrations are grouped coherently.
- Each service lifetime matches its work and sharing model.
- No singleton captures a scoped dependency.
- Scope and disposal ownership are clear, including for background work.
- Startup and scope validation pass in the relevant environment.

## Sources
- [Dependency injection in .NET](https://learn.microsoft.com/en-us/dotnet/core/extensions/dependency-injection/overview)
- [Dependency injection guidelines](https://learn.microsoft.com/en-us/dotnet/core/extensions/dependency-injection/guidelines)
- [Service lifetimes](https://learn.microsoft.com/en-us/dotnet/core/extensions/dependency-injection/service-lifetimes)

Last verified: .NET 10, 2026-12-23.
