---
name: dotnet-data-efcore-fundamentals
description: Use when configuring or reviewing EF Core DbContext setup and basic persistence. Covers context lifetime, tracking, model configuration, CRUD, and basic logging. Not for LINQ translation and query shape (see dotnet-data-efcore-querying).
---

# EF Core Fundamentals

## Scope
In: DbContext ownership, basic model configuration, change tracking, and ordinary persistence operations.
Out (see other skills): LINQ translation, loading strategy, and query shape → dotnet-data-efcore-querying.

## Workflow
1. **Inspect the data boundary.** Identify the provider, EF Core version, registration, target database, and whether this is an application or library.
2. **Choose a context lifetime.** Treat each DbContext as a short-lived unit of work; use one per request or operation and dispose it when that work completes.
3. **Configure the model deliberately.** Put reusable entity configuration in `IEntityTypeConfiguration<T>` where it improves discovery; use conventions or data annotations only when they remain clear.
4. **Make tracking intentional.** Use tracked entities when changes will be saved; use no-tracking queries for read-only entity results when identity resolution is not needed.
5. **Persist once per unit of work.** Make state changes, then call `SaveChangesAsync` with cancellation support at the application boundary.
6. **Verify.** Test against the intended relational provider for behavior involving constraints, transactions, and translation.

## DbContext ownership
- `DbContext` is not thread-safe. Never run concurrent operations through the same context instance.
- Await each asynchronous context operation before using the context again.
- Use `AddDbContext` for the common scoped application pattern; consider `IDbContextFactory<T>` for work whose lifetime is not naturally scoped.
- Use context pooling only after understanding retained state and measuring a meaningful startup/allocation benefit.
- Do not keep a context as a singleton or reuse it across unrelated units of work.
- An EF Core `InvalidOperationException` can indicate the context is unrecoverable; discard it rather than trying to continue.

## Model and persistence choices
- Prefer fluent configuration for relational details that should remain out of the domain type.
- Keep provider-specific mapping explicit when SQL Server and PostgreSQL behavior differs.
- Use `AsNoTracking` for read-only entity materialization; projection and query shape are owned by the querying skill.
- Let database constraints enforce uniqueness and referential integrity; handle expected `DbUpdateException` cases at a boundary that can translate them.
- Enable sensitive-data logging only in controlled development or test environments, never as a production default.
- Inspect generated SQL with logging or `ToQueryString` when diagnosing behavior, and redact parameter values.
- Use async APIs for I/O-bound database work; pass cancellation tokens from the caller where practical.
- Keep transactions explicit when multiple operations must commit atomically; do not assume separate contexts share a transaction.
- Treat connection resiliency and retry behavior as provider configuration that must be tested with transaction semantics.
- Use `ExecuteUpdate` and `ExecuteDelete` only when bypassing tracked entity behavior is intentional.
- Keep provider-specific behavior behind tests and configuration rather than relying on implicit defaults.

## Rules
- Never share one DbContext across threads or parallel tasks.
- Never place a DbContext in a singleton or hold it for the lifetime of an application component.
- Never enable sensitive-data logging in production by default.
- Do not assume the EF in-memory provider behaves like a relational database.
- Do not catch and ignore EF exceptions; preserve diagnostics and define a recovery or failure policy.

## Done when
- Provider, EF Core version, and context lifetime are known.
- Context ownership is scoped to a single operation and not shared concurrently.
- Tracking and configuration choices match the unit of work.
- Relational behavior is verified against the intended provider or a faithful test database.
- Logs and exceptions do not expose sensitive data.

## Sources
- [DbContext lifetime, configuration, and initialization](https://learn.microsoft.com/en-us/ef/core/dbcontext-configuration/)
- [Change tracking](https://learn.microsoft.com/en-us/ef/core/change-tracking/)
- [Tracking vs. no-tracking queries](https://learn.microsoft.com/en-us/ef/core/querying/tracking)

Last verified: EF Core 10 / .NET 10, 2026-12-23.
