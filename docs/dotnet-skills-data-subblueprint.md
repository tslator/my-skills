# .NET & C# Skills Collection — Data & Database Sub-Blueprint

Expands §4.4 of `dotnet-skills-blueprint.md`. Input for an AI agent authoring the **data-area skills**. It defines the skill set, per-skill scope, key content points, contested topics, pitfalls, and sources. It does not contain the skills themselves. Follow the template, naming, and registry rules in the other two documents (area prefix: `data`).

Target: .NET 10 LTS / EF Core 10 (note .NET 8 / EF Core 8 differences). Verify every version-specific claim against Microsoft Learn and the `dotnet/efcore` repository before writing it.

---

## 1. Area Principles

1. **Measure, don't guess.** Every performance recommendation names how to verify it (SQL logging, query plans, benchmarks).
2. **The database is part of the design.** Skills cover schema, indexes, and constraints, not only C# code.
3. **Safety in production.** Data loss, locking, and migration risks are flagged prominently.
4. **Pragmatism over dogma.** EF Core vs. Dapper, repository vs. `DbContext`, and rich domain vs. CRUD are decisions with criteria, not rules.
5. **Provider awareness.** Default examples use SQL Server and PostgreSQL (Npgsql); call out provider differences. SQLite only for demos and tests where noted.
6. **Test against the real database engine** by default (Testcontainers); explain what the in-memory provider cannot validate.

---

## 2. Skill Set Overview

| # | Skill name (proposed) | Depends on | Primary voices / sources to consult |
|---|---|---|---|
| 1 | `dotnet-data-efcore-fundamentals` | — | Julie Lerman, Microsoft Learn, Arthur Vickers/EF team blogs |
| 2 | `dotnet-data-efcore-querying` | 1 | Microsoft Learn, Julie Lerman, Khalid Abuhakmeh |
| 3 | `dotnet-data-efcore-performance` | 1, 2 | Microsoft Learn (Performance), Milan Jovanović, Stephen Toub (runtime perf context), Marc Gravell |
| 4 | `dotnet-data-efcore-modeling` | 1 | Julie Lerman, Zoran Horvat, Microsoft Learn |
| 5 | `dotnet-data-efcore-ddd-persistence` | 4 | Julie Lerman, Jimmy Bogard, Zoran Horvat, Vladimir Khorikov |
| 6 | `dotnet-data-migrations` | 1 | Microsoft Learn, Khalid Abuhakmeh, Andrew Lock |
| 7 | `dotnet-data-transactions-concurrency` | 1 | Microsoft Learn, Julie Lerman, Jimmy Bogard |
| 8 | `dotnet-data-repository-uow-decision` | 1 | Jimmy Bogard, Julie Lerman, Milan Jovanović, Steve "Ardalis" Smith |
| 9 | `dotnet-data-dapper` | — | Marc Gravell, Dapper docs, Nick Chapsas |
| 10 | `dotnet-data-sql-design-indexing` | — | Microsoft Learn (SQL Server/Postgres), Brent Ozar, Use The Index Luke |
| 11 | `dotnet-data-postgresql` | 10 | Npgsql docs, Shay Rojansky, Jeremy D. Miller (Marten) |
| 12 | `dotnet-data-nosql-documents` | — | Cosmos DB/MongoDB/Redis docs, Jeremy D. Miller, Marc Gravell, Oren Eini |
| 13 | `dotnet-data-multi-tenancy` | 1, 4 | Microsoft Learn, Milan Jovanović, Andrew Lock |
| 14 | `dotnet-data-testing` | 1 | Microsoft Learn, Testcontainers docs, Jimmy Bogard (Respawn), Milan Jovanović |
| 15 | `dotnet-data-outbox-integration` | 7 | Milan Jovanović, Jeremy D. Miller, Derek Comartin, Chris Richardson |
| 16 | `dotnet-data-caching` (shared with arch area) | 3 | Microsoft Learn (HybridCache), Marc Gravell, Stephen Toub |
| 17 | `dotnet-data-event-store-marten` (optional; cross-links arch) | 12 | Jeremy D. Miller, Marten docs |

Cross-area: security (SQL injection, encryption), observability (EF logging/OpenTelemetry), and architecture (modular monolith data isolation) are linked, not duplicated.

---

## 3. Per-Skill Specifications

Each spec lists: **Scope**, **Core guidance topics**, **Decision guide**, **Pitfalls**, **Examples to include**, **Review checklist items**.

### 3.1 `dotnet-data-efcore-fundamentals`
- **Scope:** DbContext usage, configuration, lifetime, change tracking, basic CRUD, setup.
- **Core topics:**
  - `DbContext` is a short-lived unit of work; scoped lifetime in web apps; not thread-safe.
  - `AddDbContext` vs. `AddDbContextPool` (state caveats), `IDbContextFactory<T>` for Blazor Server/background work.
  - Fluent configuration in `IEntityTypeConfiguration<T>`; `ApplyConfigurationsFromAssembly`; conventions; data annotations vs. fluent API.
  - Change tracker states; `SaveChanges` semantics; `AsNoTracking`, `AsNoTrackingWithIdentityResolution`.
  - Nullable reference types and required/optional columns; connection resiliency (`EnableRetryOnFailure`) and its interaction with user-initiated transactions.
  - Logging, `EnableSensitiveDataLogging` (dev only), `ToQueryString`.
  - Compiled models and startup time (when to bother).
- **Decision guide:** pooling vs. factory; tracking vs. no-tracking default; code-first vs. database-first (scaffolding).
- **Pitfalls:** singleton DbContext; sharing across threads/parallel `Task.WhenAll`; long-lived contexts; calling `SaveChanges` in loops; swallowing `DbUpdateException`.
- **Review checklist:** lifetime registered correctly; config in separate classes; no sensitive logging in production; async APIs with `CancellationToken`.

### 3.2 `dotnet-data-efcore-querying`
- **Scope:** writing correct LINQ queries and understanding translation.
- **Core topics:** projections with `Select`; `Include`/`ThenInclude`, filtered include, `AsSplitQuery`; `GroupBy` translation; `ExecuteSqlInterpolated`/`FromSql` (parameterization); raw SQL and keyless types; `EF.Functions`; client vs. server evaluation; pagination (keyset vs. offset); `IQueryable` vs. `IEnumerable` boundaries; global query filters (soft delete, tenant) and `IgnoreQueryFilters`; `Any`/`Count`, `FirstOrDefault` vs. `SingleOrDefault`; ordering determinism; JSON column queries; `LeftJoin`/`RightJoin` operators in recent versions (verify).
- **Decision guide:** LINQ vs. raw SQL vs. views vs. Dapper; offset vs. keyset pagination.
- **Pitfalls:** returning `IQueryable` from services leaking persistence; evaluating in memory by accident (`ToList` early); `Contains` with huge lists; string interpolation into `FromSqlRaw` (SQL injection); tracking when projecting.
- **Examples:** a before/after of an over-fetching query; safe parameterized raw SQL vs. injection-vulnerable version.

### 3.3 `dotnet-data-efcore-performance`
- **Scope:** diagnosing and fixing slow data access.
- **Core topics:**
  - Method: log SQL, count queries, inspect plans, benchmark, then change.
  - N+1 detection and fixes (projection, include, explicit batching); cartesian explosion and split queries (consistency trade-off).
  - Projection to DTOs; selecting only needed columns; no-tracking.
  - Bulk operations: `ExecuteUpdate`/`ExecuteDelete`; batching behavior of `SaveChanges`; third-party bulk libraries (licensing check).
  - Compiled queries (`EF.CompileAsyncQuery`), query caching and parameterization, `Contains` handling; avoid dynamic query shapes that bloat plan cache.
  - Indexing guidance tied to query shapes (link `sql-design-indexing`).
  - Connection pooling and pool exhaustion; `DbContext` pooling costs/benefits.
  - Streaming (`AsAsyncEnumerable`) vs. buffering; large result sets.
  - Latency vs. throughput; avoiding chatty round trips; caching (link `caching`).
- **Decision guide:** EF vs. Dapper for hot paths; split vs. single queries; compiled queries worth it?
- **Pitfalls:** premature micro-optimization; `AsSplitQuery` without ordering; loading aggregates to update one column; `.Include` chains of collections; unbounded queries; missing `CancellationToken`.
- **Examples:** query-count test using a `DbCommandInterceptor`; N+1 before/after.
- **Review checklist:** every list endpoint paginated; projections on read paths; no per-item queries in loops; indexes exist for filters/sorts.

### 3.4 `dotnet-data-efcore-modeling`
- **Scope:** mapping the domain onto relational schema.
- **Core topics:** keys (natural vs. surrogate; GUID v7 / sequential IDs, `Guid.CreateVersion7`—verify); strongly typed IDs with value converters; owned types vs. complex types (EF 8+/10 improvements—verify); value converters/comparers (enums as strings, `DateTimeOffset`, money); relationships (one-to-many, many-to-many skip navigations, required vs. optional, delete behaviors); inheritance (TPH default, TPT, TPC trade-offs); JSON columns; backing fields and private setters; shadow properties; table splitting; temporal tables; sequences, computed columns, default values; collations; precision of decimals; constraints and check constraints; nullable annotations.
- **Decision guide:** TPH/TPT/TPC; owned vs. separate entity; enum as int vs. string; GUID vs. int keys; JSON column vs. relational.
- **Pitfalls:** missing decimal precision; cascade delete cycles; many-to-many with payload hidden; EF-driven design leaking into domain; unbounded string columns; GUID clustered-index fragmentation.
- **Examples:** strongly typed ID; value object (Money) mapping; configuration class.

### 3.5 `dotnet-data-efcore-ddd-persistence`
- **Scope:** persisting aggregates and rich domain models with EF Core.
- **Core topics:** aggregate = consistency boundary = transaction boundary; one repository/loader per aggregate root (if used); private constructors/backing fields; encapsulated collections (`IReadOnlyCollection`); references between aggregates by ID; domain events dispatched around `SaveChanges` (before/after commit trade-offs); value objects as owned/complex types; optimistic concurrency on aggregates; read models bypassing aggregates (CQRS-lite); avoiding lazy loading.
- **Decision guide:** full DDD vs. anemic CRUD (criteria); separate persistence model vs. mapping domain directly; dispatch events pre- vs. post-commit.
- **Pitfalls:** navigation properties across aggregates; loading whole aggregate for reads; domain events lost on failure (link `outbox`); EF-required parameterless constructors polluting design.
- **Note:** represent Julie Lerman / Jimmy Bogard / Zoran Horvat positions fairly; verify attributions.

### 3.6 `dotnet-data-migrations`
- **Scope:** evolving schema safely.
- **Core topics:** creating/reviewing migrations (always read the generated code and SQL); naming; one migration per change; idempotent SQL scripts and migration bundles for deployment; do **not** run `Migrate()` at app startup in multi-instance production (explain risks and acceptable cases); seeding with `UseSeeding`/`UseAsyncSeeding` (EF 9+, verify) vs. `HasData`; expand/contract pattern for zero-downtime; data migrations and backfills in batches; renaming vs. drop/add; squashing history; multiple contexts/modules; handling model snapshot merge conflicts; pending model changes warning; database-first scaffolding alternative; DACPAC/Flyway/DbUp as alternatives.
- **Decision guide:** EF migrations vs. SQL-first tools; startup migrate vs. pipeline step vs. bundle.
- **Pitfalls:** destructive operations unreviewed; long locks on big tables; adding non-null column without default; migrations with environment-specific logic; editing applied migrations.
- **Review checklist:** SQL script reviewed; rollback/forward plan; backward-compatible with previous app version.

### 3.7 `dotnet-data-transactions-concurrency`
- **Scope:** correctness under concurrent writes.
- **Core topics:** `SaveChanges` is transactional by default; explicit transactions (`BeginTransactionAsync`), savepoints; execution strategies + retry + transactions (`ExecuteInTransactionAsync`); `TransactionScope` caveats and async flow; isolation levels (read committed snapshot, snapshot, serializable) and provider differences; optimistic concurrency (`[ConcurrencyCheck]`, `rowversion`, Postgres `xmin`), `DbUpdateConcurrencyException` resolution strategies; pessimistic locking via raw SQL (`UPDLOCK`, `FOR UPDATE`); idempotent operations; unique constraints as the true guard against duplicates; deadlock handling; distributed transactions are rarely the answer (link outbox/sagas).
- **Pitfalls:** check-then-insert races; swallowing concurrency exceptions; long transactions holding locks; mixing multiple DbContexts without shared transaction.

### 3.8 `dotnet-data-repository-uow-decision`
- **Scope:** a pure decision skill on abstractions over EF Core.
- **Core topics:** `DbContext` already implements Unit of Work and `DbSet` repository-like behavior; reasons people add repositories (testability, aggregate-focused API, encapsulating queries, swapping ORMs); reasons against (leaky `IQueryable`, generic repository anti-pattern, duplicated API, mock-based tests that don't test SQL); alternatives: direct `DbContext` in handlers/slices, specifications/query objects, aggregate-specific repositories, read-side queries direct to DB.
- **Required structure:** a table of positions with criteria (team size, domain complexity, testing approach, architecture style); an explicit statement that this is contested and which conditions favor each option.
- **Pitfalls:** generic `IRepository<T>` exposing everything; repository per table; repository returning `IQueryable`; UoW wrapper that merely forwards `SaveChanges`.

### 3.9 `dotnet-data-dapper`
- **Scope:** Dapper and micro-ORM usage, alone or alongside EF Core.
- **Core topics:** parameterization always; `QueryAsync`, `QueryFirstOrDefault`, multi-mapping, multiple result sets, `DynamicParameters`, table-valued/array parameters, `CommandDefinition` with cancellation; connection lifetime (`IDbConnection` factory, open late/close early); transactions shared with EF Core (`GetDbConnection`/`UseTransaction`); mapping conventions (`MatchNamesWithUnderscores`); Dapper.AOT (verify status); Dapper for read models in CQRS; avoiding string concatenation; stored procedures when appropriate.
- **Decision guide:** EF vs. Dapper vs. both (criteria: complex reporting SQL, perf-critical reads, team SQL skills, need for change tracking/migrations).
- **Pitfalls:** SQL injection via concatenation; `IN` lists mishandled; `SELECT *`; connection leaks; buffered vs. unbuffered misuse; type-handler gaps for `DateOnly`/enums/strongly typed IDs.

### 3.10 `dotnet-data-sql-design-indexing`
- **Scope:** relational fundamentals every .NET developer needs; provider-neutral with SQL Server and PostgreSQL notes.
- **Core topics:** normalization and when to denormalize; constraints (PK/FK/unique/check) as correctness tools; index types (clustered, non-clustered, covering/included columns, filtered/partial, composite order); reading execution plans; sargability; parameter sniffing (SQL Server); statistics; pagination performance; locking and isolation basics; deadlocks; naming conventions (snake_case for Postgres, with EF naming convention package—verify); schema organization; soft-delete trade-offs; auditing/temporal; data types (decimal, datetime2, `timestamptz`, uuid); collations/case sensitivity.
- **Pitfalls:** indexing every column; functions on indexed columns; implicit conversions; over-wide clustered keys; missing FK indexes.

### 3.11 `dotnet-data-postgresql`
- **Scope:** Npgsql/EF Core with PostgreSQL specifics.
- **Core topics:** `timestamptz` and UTC handling; `jsonb`; arrays; enums; full-text search; `citext`; identity vs. serial; `xmin` concurrency; connection pooling and PgBouncer; `NpgsqlDataSource`; snake_case naming; extensions; bulk copy (`COPY`); `LISTEN/NOTIFY`; partitioning basics; vacuum awareness; Marten as document/event store alternative (link).
- **Pitfalls:** `DateTime` kind errors; case-sensitive comparisons; prepared statements through poolers.

### 3.12 `dotnet-data-nosql-documents`
- **Scope:** when and how to use non-relational stores.
- **Core topics:** choosing (document, key-value, wide-column, graph) by access pattern; Cosmos DB (partition key design, RU cost, EF Core Cosmos provider limits, consistency levels); MongoDB (.NET driver, EF Core provider status—verify, schema design embed vs. reference); Redis (StackExchange.Redis: multiplexer reuse, data structures, expiry, not a primary store by default); Marten (PostgreSQL documents/events); RavenDB (Oren Eini); polyglot persistence costs.
- **Pitfalls:** hot partitions; relational thinking in document stores; cross-document transactions assumptions; Redis connection per request.

### 3.13 `dotnet-data-multi-tenancy`
- **Scope:** isolating tenant data.
- **Core topics:** models (database-per-tenant, schema-per-tenant, shared schema with `TenantId`); tenant resolution (host, header, claim); tenant-aware `DbContext` via `ITenantProvider`; global query filters and their bypass risks; per-tenant connection strings and context pooling caveats; per-tenant migrations; indexes starting with `TenantId`; cross-tenant admin queries; Postgres row-level security / SQL Server RLS; noisy neighbor; backup/restore and data export; compliance.
- **Decision guide:** isolation vs. cost vs. operational complexity.
- **Pitfalls:** forgetting filter on raw SQL/Dapper; caching without tenant key; background jobs lacking tenant context; model caching with dynamic schema.

### 3.14 `dotnet-data-testing`
- **Scope:** testing data access.
- **Core topics:** why not rely on InMemory (no relational behavior, constraints, transactions, translation differences); SQLite in-memory caveats; Testcontainers with the real engine; shared container per test run + per-test reset (Respawn / transactions / template databases); `WebApplicationFactory` DbContext replacement; applying migrations in tests; seeding builders; testing migrations; testing concurrency and constraint violations; query-count assertions; parallel test isolation; speed tips (container reuse, schema snapshot).
- **Decision guide:** real DB vs. SQLite vs. fakes vs. repository mocks.
- **Pitfalls:** shared mutable DB between tests; leaking state; time-dependent data; tests that pass on InMemory but fail in production.

### 3.15 `dotnet-data-outbox-integration`
- **Scope:** reliable publishing of events/messages with database changes.
- **Core topics:** dual-write problem; transactional outbox (table, background publisher, polling vs. CDC); inbox/idempotent consumer; ordering and deduplication; library support (Wolverine, MassTransit, NServiceBus, CAP — compare fairly); cleanup/retention; failure and poison handling; observability (lag metrics).
- **Pitfalls:** publishing before commit; non-idempotent handlers; outbox table growth; multi-instance publishers without locking.

### 3.16 `dotnet-data-caching`
- **Scope:** caching data reads (shared with architecture area; keep one canonical skill and cross-link).
- **Core topics:** `IMemoryCache`, `IDistributedCache`, `HybridCache` (stampede protection, tags—verify), output/response caching; keys, expiration, invalidation; cache-aside; second-level cache for EF (generally third-party; caution); consistency expectations; Redis considerations; multi-tenant keys.
- **Pitfalls:** caching without invalidation plan; caching mutable entities; stampedes; unbounded memory.

### 3.17 `dotnet-data-event-store-marten` (optional)
- **Scope:** document and event storage on PostgreSQL with Marten; coordinate with the event-sourcing architecture skill to avoid duplication. Topics: documents, event streams, projections (inline/async/live), snapshots, concurrency, multi-tenancy, testing, integration with Wolverine. Source primarily Jeremy D. Miller and Marten docs.

---

## 4. Cross-Cutting Content Requirements for Every Data Skill

- **Security:** parameterization, least-privilege DB accounts, connection-string secrets, encryption at rest/in transit, PII handling, auditing.
- **Observability:** EF/ADO.NET OpenTelemetry instrumentation, slow-query logging, correlation IDs.
- **Cancellation & async:** all I/O async with `CancellationToken`.
- **Provider notes:** explicit SQL Server vs. PostgreSQL differences where behavior diverges.
- **Version notes:** EF Core 8 vs. 9 vs. 10 features, flagged "verify".
- **Testing:** how to test the guidance (link `data-testing`).
- **AOT/trimming:** EF Core's AOT/compiled-model status (verify; historically limited).

---

## 5. Contested Topics in the Data Area (document all sides)

| Topic | Positions to represent | Deciding criteria |
|---|---|---|
| Repository over EF Core | Unneeded abstraction vs. aggregate boundary/encapsulation | Domain complexity, test strategy, architecture |
| Generic repository | Almost always an anti-pattern vs. convenience | Team size, consistency needs |
| EF vs. Dapper | One tool vs. both | Read/write split, performance needs |
| In-memory provider vs. real DB tests | Fast vs. faithful | Confidence needed, CI speed |
| Auto-migrate at startup | Convenient vs. unsafe | Instance count, rollout strategy |
| Rich domain mapping directly vs. separate persistence model | Fewer classes vs. purity | EF constraint tolerance |
| GUID vs. int vs. sequential GUID/UUIDv7 keys | Distribution vs. index locality | Scale, merging, exposure of IDs |
| Soft delete | Auditable vs. complexity | Compliance, query filter hazards |
| Stored procedures | Control/performance vs. testability/versioning | Org policy, DBA involvement |
| Lazy loading | Convenience vs. hidden N+1 | Generally discouraged; document exceptions |
| Domain events pre- vs. post-commit | Atomicity vs. consistency | Need for outbox |
| Offset vs. keyset pagination | Simplicity vs. performance | Dataset size, jump-to-page needs |

---

## 6. Sources to Research (starting points)

- **Official:** Microsoft Learn — EF Core docs (What's New per version, Performance, Modeling, Migrations, Testing), Npgsql docs, SQL Server and Azure Cosmos DB docs, `dotnet/efcore` issues and design discussions, .NET blog EF posts.
- **Community (verify attribution before using names):**
  - Julie Lerman — EF Core and DDD persistence, DbContext practices.
  - Jimmy Bogard — aggregates with EF, Respawn, repository skepticism, vertical slice + direct DbContext.
  - Milan Jovanović — EF Core performance, outbox, multi-tenancy, repository discussions.
  - Marc Gravell — Dapper, Redis, serialization performance.
  - Jeremy D. Miller — Marten, Wolverine outbox, event sourcing.
  - Zoran Horvat — domain modeling, value objects, persistence ignorance.
  - Khalid Abuhakmeh, Andrew Lock, Steve Gordon, Nick Chapsas, Derek Comartin, Vladimir Khorikov, Oren Eini, Brent Ozar, Markus Winand (Use The Index, Luke).
- **Patterns:** Martin Fowler's *Patterns of Enterprise Application Architecture*; microservices.io (outbox, saga).

---

## 7. Authoring Order for the Data Area

1. `efcore-fundamentals` → `efcore-querying` → `efcore-performance`
2. `sql-design-indexing` → `efcore-modeling` → `migrations`
3. `transactions-concurrency` → `data-testing`
4. `repository-uow-decision` → `efcore-ddd-persistence`
5. `dapper` → `postgresql` → `caching`
6. `outbox-integration` → `multi-tenancy`
7. `nosql-documents` → `event-store-marten`

---

## 8. Bundle Mapping for Data Skills

(Bundles themselves are defined per the router document; names below must resolve against the registry.)

| Bundle | Data skills included |
|---|---|
| web-api-starter | fundamentals, querying, migrations, data-testing |
| efcore-performance-tuning | performance, querying, sql-design-indexing, transactions-concurrency, caching |
| domain-modeling-ddd | efcore-modeling, ddd-persistence, repository-uow-decision |
| modular-monolith | multi-tenancy (optional), outbox-integration, migrations (multi-context) |
| cqrs-and-messaging | outbox-integration, transactions-concurrency, dapper (read side) |
| legacy-modernization | migrations, fundamentals (EF6 → EF Core notes) |

---

## 9. Router Keywords (seed list)

`DbContext`, `EF Core`, `Entity Framework`, `LINQ to Entities`, `Include`, `N+1`, `AsNoTracking`, `migration`, `Add-Migration`, `dotnet ef`, `rowversion`, `concurrency token`, `transaction`, `isolation level`, `deadlock`, `Dapper`, `index`, `execution plan`, `parameter sniffing`, `Postgres`, `Npgsql`, `jsonb`, `Cosmos`, `MongoDB`, `Redis`, `Marten`, `outbox`, `tenant`, `query filter`, `soft delete`, `Testcontainers`, `Respawn`, `value converter`, `owned type`, `TPH`, `strongly typed id`, `repository`, `unit of work`, `HybridCache`.

---

## 10. Acceptance Checklist (Data Area)

- [ ] Each skill has frontmatter, scope, decision guide, pitfalls, examples, checklist, sources.
- [ ] Contested topics in §5 each appear in at least one skill's decision guide.
- [ ] SQL injection and parameterization addressed in querying, Dapper, and testing skills.
- [ ] Production-safety warnings present in migrations, performance (bulk ops), and transactions.
- [ ] Provider differences (SQL Server vs. PostgreSQL) noted wherever behavior differs.
- [ ] No duplication between `data-caching` and architecture caching skill (one canonical, one pointer).
- [ ] All EF Core version-specific claims verified against current docs and dated.
- [ ] Router keywords and registry metadata supplied for every skill.
