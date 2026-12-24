---
name: dotnet-data-migrations
description: Use when evolving a relational schema with EF Core migrations. Covers migration review, scripts and bundles, rollout safety, and model snapshots. Not for DbContext configuration and ordinary data access (see dotnet-data-efcore-fundamentals).
Depends-on: dotnet-data-efcore-fundamentals
---

# EF Core Migrations

## Scope
In: creating, reviewing, and preparing EF Core schema changes for safe deployment.
Out (see other skills): DbContext registration and ordinary persistence setup → dotnet-data-efcore-fundamentals.

## Workflow
1. **Inspect current state.** Confirm the provider, context, migration assembly, last applied migration, and the application's deployment topology.
2. **Create a focused migration.** Scaffold for one coherent schema change, then read both generated migration code and the generated SQL.
3. **Review data and availability risk.** Check table size, locks, defaults, nullability, backfill cost, and compatibility with the currently running application.
4. **Choose a deployment artifact.** Use a reviewed SQL script when approval or DBA control is required; use a migration bundle for automation when the generated operations do not require manual SQL review.
5. **Plan rollout.** Prefer expand/contract for changes that overlap with old and new application versions; schedule backfills separately when they may be large.
6. **Verify.** Apply the artifact to a representative database, inspect the resulting schema/data, and rehearse recovery or forward-fix steps.

## Migration review
- Generated migrations are proposals, not reviewed truth. Detect accidental drop-and-recreate operations, destructive column changes, and unexpected table rebuilds.
- Renames may scaffold as drop/add; verify intent and preserve data with an explicit rename when appropriate.
- Adding a non-null column to a populated table requires a safe backfill/default strategy.
- Keep historical migrations independent of current entity CLR types; those types may change later.
- Do not edit a migration already applied to a shared environment. Add a new migration to correct it.
- Keep migration creation reproducible and resolve model snapshot conflicts deliberately.
- Review indexes, foreign keys, and default constraints as part of the migration, not only the CLR model diff.
- Separate schema deployment from application rollout when old and new binaries need an overlap period.
- For destructive changes, preserve a tested backup/restore path and verify the expected data-loss boundary.
- Review migration operations for provider-specific SQL and test them with the target provider.

## Deployment choices
| Artifact | Prefer when | Trade-off |
|---|---|---|
| Reviewed SQL script | A human or DBA must inspect or alter operations before deployment | Deployment tooling must apply it to the correct migration state. |
| Idempotent SQL script | One artifact must support databases at different known migration levels | Still review generated SQL and coordinate application compatibility. |
| Migration bundle | Automated deployment needs a self-contained executable | SQL operations are not as directly reviewable as a script. |
| Runtime migration | A controlled deployment accepts startup-time schema change risk | Avoid by default in multi-instance production; coordinate permissions and concurrent startup. |

## Rules
- Never apply generated migration SQL without reviewing it first.
- Never remove or rewrite a migration already applied to a shared or production database.
- Never deploy a breaking schema change without accounting for versions of the application that may still be running.
- Never run large data backfills as one unbounded migration transaction without evaluating lock and rollback impact.
- Do not grant the application runtime identity schema-owner permissions solely to simplify migrations.

## Done when
- Migration code and generated SQL match the intended schema change.
- Data preservation, locking, compatibility, and rollout order are assessed.
- The deployment artifact and required permissions are explicit.
- A representative application and database version pair has been tested.
- A recovery or forward-fix plan exists for a failed deployment.

## Sources
- [Migrations overview](https://learn.microsoft.com/en-us/ef/core/managing-schemas/migrations/)
- [Applying migrations](https://learn.microsoft.com/en-us/ef/core/managing-schemas/migrations/applying)
- [Managing migrations](https://learn.microsoft.com/en-us/ef/core/managing-schemas/migrations/managing)

Last verified: EF Core 10 / .NET 10, 2026-12-23.
