---
name: dotnet-data-efcore-querying
description: Use when writing, reviewing, or diagnosing EF Core queries. Covers translation, projections, loading related data, pagination, and parameterized raw SQL. Not for DbContext lifetime and baseline setup (see dotnet-data-efcore-fundamentals).
Depends-on: dotnet-data-efcore-fundamentals
---

# EF Core Querying

## Scope
In: LINQ queries translated by EF Core, result shaping, and safe use of raw SQL.
Out (see other skills): context setup, ownership, and change-tracker fundamentals → dotnet-data-efcore-fundamentals.

## Workflow
1. **State the required result.** List the columns, related data, ordering, and maximum result size the caller needs.
2. **Keep work server-side.** Compose the `IQueryable` while it is backed by the context; avoid materializing early and filtering large sets in memory.
3. **Project at the boundary.** Select only the values required by the caller rather than returning large entity graphs for read-only screens or API responses.
4. **Load relationships intentionally.** Decide between projection, eager loading, explicit loading, and split queries based on the needed data and round-trip/consistency trade-offs.
5. **Make ordering and bounds explicit.** Paginate large collections, use a deterministic order, and consider keyset pagination when offset scans become costly.
6. **Inspect and verify.** Review generated SQL and query plans for important queries; test that the expected number and shape of database calls occur.

## Query-shape decisions
- Prefer a projection with `Select` for read models. It constrains selected columns and avoids loading unused properties.
- Use `Include` when the operation needs entity relationships for updates or behavior; avoid long include chains that materialize unnecessary graphs.
- Use `AsSplitQuery` when a single query joining several collections would cause cartesian expansion; account for additional round trips and consistency.
- Use `AsNoTracking` for read-only entity results when tracking and identity resolution are not required. A projection of scalar/DTO values is often clearer.
- Use `Any` for existence checks; use `Count` only when the count itself is required.
- Use `FirstOrDefault` when any matching row is acceptable; use `SingleOrDefault` when uniqueness is part of the required contract.

## SQL and boundaries
- EF Core translates expression trees; not every .NET method has a server-side translation. Check behavior for the provider and version in use.
- Keep `IQueryable` inside the persistence boundary unless the API explicitly makes query composition a supported contract.
- Parameterize raw SQL. Use the interpolated APIs intended for parameters; never concatenate untrusted values into SQL text.
- Apply ordering before pagination and include a stable tie-breaker to avoid rows shifting unpredictably between pages.
- Avoid client evaluation over an unbounded result set. Materialize only after server-side filtering and projection.
- Log query counts and inspect SQL before guessing at N+1 or over-fetching problems.
- Avoid lazy loading in request paths where it can hide database round trips; make relationship access visible in query design.
- Use compiled queries only after profiling demonstrates repeated query compilation is a relevant cost.
- Check cancellation and timeout behavior on long-running queries and propagate cancellation from the request.
- Use provider-compatible query expressions and confirm translation with the production database provider.

## Rules
- Never interpolate untrusted data into raw SQL.
- Never return an unbounded collection from a potentially large query.
- Never call `ToList` early merely to make a later LINQ operator compile.
- Never add `Include` reflexively when a projection better expresses the result.
- Never claim a query is performant without inspecting its generated SQL or measuring the relevant path.

## Done when
- The query returns only the data needed by its consumer.
- Server-side filtering, stable ordering, and pagination are explicit where appropriate.
- Related data loading has a reasoned strategy and no accidental N+1 pattern.
- SQL is parameterized and has been inspected for important paths.
- Provider-specific translation is verified by tests or documentation.

## Sources
- [Efficient querying](https://learn.microsoft.com/en-us/ef/core/performance/efficient-querying)
- [Tracking vs. no-tracking queries](https://learn.microsoft.com/en-us/ef/core/querying/tracking)
- [Complex query operators](https://learn.microsoft.com/en-us/ef/core/querying/complex-query-operators)

Last verified: EF Core 10 / .NET 10, 2026-12-23.
