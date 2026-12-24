---
name: dotnet-options-configuration
description: Use when binding application configuration to typed .NET options. Covers options lifetimes, validation, named options, reload behavior, and avoiding IConfiguration leakage. Not for service registrations and lifetime design (see dotnet-dependency-injection).
Depends-on: dotnet-dependency-injection
---

# .NET Options and Configuration

## Scope
In: mapping configuration into typed settings and validating them at the application boundary.
Out (see other skills): service registration, general dependency lifetimes, and scopes → dotnet-dependency-injection.

## Workflow
1. **Find the configuration boundary.** Identify the source and precedence of settings, the environment, and whether values can change while the process runs.
2. **Define a focused options type.** Group related settings, use meaningful names, and avoid passing `IConfiguration` through business logic.
3. **Bind and validate at startup.** Register the section and validate required values, ranges, and cross-field constraints before the application serves work.
4. **Choose the consumer lifetime.** Use `IOptions<T>` for stable settings, `IOptionsSnapshot<T>` for per-scope snapshots, or `IOptionsMonitor<T>` when a singleton must observe supported reloads.
5. **Protect secrets.** Keep credentials out of source, logs, and ordinary configuration examples; use the deployment's secret or identity mechanism.
6. **Verify.** Test valid configuration, missing required values, invalid values, and reload behavior if the application supports reload.

## Options lifetime guide
| Interface | Intended use | Caution |
|---|---|---|
| `IOptions<T>` | Stable options consumed by services | Does not provide per-request snapshots or change notifications. |
| `IOptionsSnapshot<T>` | Scoped consumers that need a snapshot per scope | Scoped; do not inject into a singleton. |
| `IOptionsMonitor<T>` | Singleton consumers that need current values or change notifications | Reload support depends on the provider and consumer behavior. |

## Binding and validation
- Use a dedicated options class for each coherent section rather than one global settings object.
- Validate required values and ranges close to startup; use `ValidateOnStart` where supported by the target framework.
- Use `ValidateDataAnnotations` for straightforward attribute-based constraints and a custom validator for cross-property or domain-specific rules.
- Treat configuration input as untrusted: binding does not guarantee that values are safe, secret, or semantically valid.
- Do not cache a snapshot in a singleton if settings are expected to reload.
- Make provider precedence explicit when local JSON, environment variables, command-line arguments, and secret stores can overlap.
- Use named options only when multiple configurations of the same options type are genuinely needed.
- Keep options properties simple to bind; put validation in options validators rather than property setters with hidden side effects.
- Document which values are required in each environment without documenting their secret contents.
- `IOptionsMonitor<T>` change notifications do not make a consumer's mutable state thread-safe.
- Test the actual provider and reload mechanism used in deployment when dynamic updates are important.
- Fail at startup with the section or setting name, but never include a secret value in the diagnostic.

## Rules
- Never commit credentials or production secrets in configuration files.
- Never inject `IConfiguration` broadly when a typed options contract is sufficient.
- Never assume a required configuration value exists; fail clearly during startup or explicit validation.
- Never log full options objects that may contain secrets or personal data.
- Do not assume reload works for every provider or consumer; test the behavior that deployment relies on.

## Done when
- Settings are grouped into focused typed options and bound at the composition boundary.
- Required values and constraints fail fast with actionable diagnostics.
- The consumer uses an options interface appropriate to its lifetime and reload needs.
- Secret values are not committed, returned to users, or written to logs.
- Configuration precedence and required deployment values are documented.

## Sources
- [Options pattern in .NET](https://learn.microsoft.com/en-us/dotnet/core/extensions/options)
- [Configuration in .NET](https://learn.microsoft.com/en-us/dotnet/core/extensions/configuration)
- [Options validation](https://learn.microsoft.com/en-us/dotnet/core/extensions/options#options-validation)

Last verified: .NET 10, 2026-12-23.
