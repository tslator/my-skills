# .NET & C# Skills Collection — Source Blueprint for an AI Agent

## 1. Purpose and Audience

This document is **input for an AI agent** that will author a collection of separate, segregated "skills" for .NET and C# development. It is *not* the skills themselves. It defines scope, taxonomy, authoring rules, source guidance, and quality criteria so that the agent can produce consistent, accurate, independently usable skills.

**The agent should:**
1. Read this document fully.
2. Research current primary sources (official docs, the community authors listed in §6) to verify details.
3. Produce one self-contained skill per topic listed in §4, following the structure in §3.

**The agent should not:** copy articles or blog text, invent quotes, or attribute opinions to a person without a verifiable source.

---

## 2. Guiding Principles

- **Segregated.** Each skill covers one topic, is usable alone, and has a clear trigger. Cross-reference other skills by name rather than duplicating content.
- **Current.** Target the latest LTS .NET (.NET 10 / C# 14 as of late 2026) and note differences for .NET 8 where relevant. Verify against official docs before stating version-specific facts.
- **Opinionated but honest.** Present a recommended default, state the trade-offs, and say when the opposite choice is correct. Many topics (e.g., repository pattern over EF Core, MediatR, Clean Architecture vs. Vertical Slice) are contested among the community figures; represent the debate fairly.
- **Actionable.** Include rules, decision criteria, short code examples, and anti-patterns — not just theory.
- **Original wording.** Summarize ideas in your own words, credit the source of the idea, and link to it. Never reproduce paid course or long blog content.
- **Verifiable.** Prefer official Microsoft documentation, library repositories, and the authors' own publications. Mark anything uncertain as "verify".
- **Concise.** Skill bodies should be short enough to load into an agent's context; move long reference material into separate reference files.

---

## 3. Skill Authoring Template

Each skill should be its own folder (e.g., `dotnet-async-await/`) containing a `SKILL.md` and optional `references/` and `examples/` files.

### 3.1 `SKILL.md` structure

```markdown
---
name: <kebab-case-unique-name>
description: <1–3 sentences: what it does AND when to use it, with trigger keywords>
---

# <Skill Title>

## When to use
- Concrete situations / user phrasings that should trigger this skill
## When NOT to use
- Adjacent topics → name the other skill

## Core guidance
- Numbered rules / defaults, most important first

## Decision guide
- If X then Y (short table or bullets, with trade-offs)

## Examples
- Minimal "good" and "bad" code, each commented with why

## Common pitfalls / anti-patterns
## Review checklist
- Items an agent can verify against a codebase

## Sources & further reading
- Official docs + author/article links (title, author, URL)
```

### 3.2 Rules for every skill
- `description` must state both **what** and **when**; this is what drives skill selection.
- Keep a single responsibility; split if a skill exceeds roughly 400–500 lines.
- Code must compile conceptually on the target version; use nullable reference types, file-scoped namespaces, and modern C# idioms unless demonstrating legacy code.
- Include a **"Last verified"** note with the .NET version and date.
- Use neutral naming for sample domains (Orders, Customers, Invoices).
- No secrets, no real credentials, no proprietary content.

---

## 4. Proposed Skill Taxonomy

Suggested grouping; the agent may split or merge where it improves cohesion. Each bullet is a candidate skill.

### 4.1 Language & Coding (C#)
- **Modern C# features** — records, pattern matching, collection expressions, primary constructors, `required`/`init`, extension members, `field` keyword, spans.
- **Nullable reference types** — enabling, annotating, migration strategy, avoiding `!`.
- **Immutability & value semantics** — records vs. classes vs. structs, defensive copies, `readonly struct`.
- **LINQ** — correct use, deferred execution, allocation costs, when to avoid.
- **Async/await & concurrency** — `Task`, `ValueTask`, cancellation, `ConfigureAwait`, avoiding sync-over-async, `Task.WhenAll`, `Channel<T>`, `IAsyncEnumerable`, `async void`, fire-and-forget, `SemaphoreSlim`, thread-safety.
- **Error handling** — exceptions vs. result types, exception filters, custom exceptions, guard clauses, avoiding exceptions for control flow.
- **Naming, formatting & code style** — .NET naming guidelines, `.editorconfig`, analyzers.
- **Collections, equality & hashing** — `IEquatable<T>`, `GetHashCode`, dictionary/set choice, immutable collections, frozen collections.
- **Strings, text & globalization** — `StringBuilder`, interpolation handlers, culture, encoding, `string.Create`.
- **Memory & performance fundamentals** — allocations, `Span<T>`, `ArrayPool`, pooling, GC basics, struct pitfalls.
- **Reflection, source generators & attributes** — when to use, AOT/trimming implications.
- **Dates and time** — `TimeProvider`, `DateTimeOffset`, time zones, testability.

### 4.2 Design Principles & Patterns
- **SOLID in practice** — pragmatic application, over-abstraction warnings.
- **Domain-Driven Design tactical patterns** — entities, value objects, aggregates, domain events, repositories, domain services.
- **Domain-Driven Design strategic patterns** — bounded contexts, ubiquitous language, context maps, anti-corruption layer.
- **Rich domain models & "make illegal states unrepresentable"** — encapsulation, factory methods, invariants, avoiding anemic models.
- **Functional-style C#** — `Result`/`Option` patterns, pure functions, railway-oriented programming, composition.
- **Gang-of-Four patterns in modern .NET** — strategy, decorator, factory, observer, specification, and the language/framework features that replace some of them.
- **Mediator, CQRS & messaging patterns** — commands/queries, handlers, pipeline behaviors, outbox/inbox, sagas; with an honest view of libraries vs. hand-rolled.
- **Dependency injection** — lifetimes, composition root, keyed services, avoiding service locator, captive dependencies, `IOptions<T>`.
- **Validation** — FluentValidation, data annotations, domain vs. input validation.
- **Mapping** — manual mapping vs. libraries, trade-offs, where mapping belongs.
- **Specification & query-object patterns.**
- **Refactoring & code smells** — safe refactoring steps, replacing conditionals, primitive obsession, tell-don't-ask.

### 4.3 Architecture
- **Architecture style selection** — modular monolith, microservices, layered, Clean/Onion/Hexagonal, Vertical Slice; decision criteria.
- **Vertical Slice Architecture** — feature folders, slice isolation, shared kernel.
- **Clean Architecture** — layers, dependency rule, pragmatic variants and criticisms.
- **Modular monolith** — module boundaries, public contracts, data isolation, in-process integration events.
- **Microservices & distributed systems** — service boundaries, resilience, idempotency, eventual consistency, distributed tracing.
- **Event-driven architecture & messaging** — MassTransit, Wolverine, NServiceBus, Azure Service Bus, RabbitMQ, Kafka basics; at-least-once delivery, outbox.
- **Event sourcing** — when appropriate, Marten, projections, snapshots, upcasting, pitfalls.
- **API design** — Minimal APIs vs. controllers, REST conventions, versioning, ProblemDetails (RFC 9457), pagination, idempotency keys, OpenAPI.
- **gRPC, GraphQL & real-time** — SignalR, gRPC, HotChocolate; when to choose each.
- **Aspire & cloud-native** — .NET Aspire app model, service discovery, orchestration, containers, health checks.
- **Resilience** — Polly/`Microsoft.Extensions.Resilience`, retry, circuit breaker, timeout, hedging, bulkheads.
- **Caching** — `HybridCache`, `IMemoryCache`, distributed cache, output caching, invalidation strategies.
- **Background processing & scheduling** — `BackgroundService`, Hangfire, Quartz.NET, Wolverine/MassTransit jobs.
- **Architecture decision records & fitness tests** — ADRs, NetArchTest/ArchUnitNET.

### 4.4 Data & Database
- **EF Core fundamentals** — DbContext lifetime, tracking vs. no-tracking, change tracker, configuration via `IEntityTypeConfiguration`.
- **EF Core performance** — N+1, projections, split queries, compiled queries, bulk operations (`ExecuteUpdate`/`ExecuteDelete`), indexes, logging SQL.
- **EF Core modeling** — value objects/owned types, value converters, strongly typed IDs, inheritance mapping, JSON columns, complex types.
- **Migrations & schema management** — migration bundles, idempotent scripts, zero-downtime changes, seeding, production safety.
- **Concurrency & transactions** — optimistic concurrency tokens, isolation levels, `TransactionScope`, unit of work.
- **Repository & Unit of Work debate over EF Core** — when a repository adds value and when `DbContext` is already one.
- **Dapper & micro-ORMs** — when to use, parameterization, multi-mapping, mixing with EF Core.
- **SQL Server & PostgreSQL practices** — indexing, query plans, parameter sniffing, schemas, JSONB, naming conventions.
- **NoSQL & document stores** — Cosmos DB, MongoDB, Marten (PostgreSQL documents), Redis.
- **Multi-tenancy** — schema/row/database per tenant, query filters, tenant resolution.
- **Data access in tests** — Testcontainers, in-memory limitations, respawn/reset strategies.

### 4.5 Web & Application Frameworks
- **ASP.NET Core request pipeline** — middleware, filters, endpoint filters, routing, model binding.
- **Authentication & authorization** — JWT, OIDC, cookies, policies, resource-based auth, Identity, Duende/OpenIddict/Keycloak, passkeys.
- **Blazor** — render modes, state management, component design, forms and validation.
- **Razor Pages / MVC** — structure and when still appropriate.
- **Configuration & options** — configuration providers, secrets, `IOptionsMonitor`, validation on start.
- **Logging, metrics & tracing** — `ILogger`, structured logging, Serilog, OpenTelemetry, high-performance logging.
- **Health checks & diagnostics.**
- **HTTP clients** — `IHttpClientFactory`, typed clients, resilience handlers, refit.
- **Desktop/mobile/other** (optional) — MAUI, WPF/MVVM, console tooling, worker services.

### 4.6 Testing & Quality
- **Testing strategy** — pyramid vs. trophy, what to test at which level.
- **Unit testing** — xUnit (v3), naming, AAA, test data builders, avoiding over-mocking, NSubstitute/Moq tradeoffs, AutoFixture/Bogus.
- **Integration testing** — `WebApplicationFactory`, Testcontainers, database reset, auth in tests.
- **Architecture tests, mutation testing, snapshot/approval testing** (Verify).
- **Property-based & contract testing.**
- **Code analysis & quality gates** — Roslyn analyzers, nullable warnings as errors, SonarQube, code coverage interpretation.
- **Benchmarking** — BenchmarkDotNet methodology and pitfalls.

### 4.7 Tooling, DevOps & Operations
- **Solution structure & central package management** — `Directory.Build.props`, `Directory.Packages.props`, SDK pinning.
- **CLI & build** — `dotnet` CLI, multi-targeting, publishing, trimming, Native AOT, single-file.
- **CI/CD** — GitHub Actions / Azure DevOps pipelines, versioning, NuGet packaging.
- **Containers & deployment** — Docker for .NET, chiseled images, Kubernetes basics, Azure App Service/Container Apps.
- **Security practices** — OWASP top 10 for .NET, secrets management, input validation, dependency scanning, data protection API, CORS, rate limiting.
- **Upgrade & migration** — .NET Framework → modern .NET, .NET upgrade assistant, breaking-change review.
- **Debugging & diagnostics** — dotnet-trace/-counters/-dump, memory leaks, deadlock analysis.

### 4.8 Professional Practice
- **Code review guidance for .NET.**
- **Writing maintainable code** — readability, comments, small functions, cohesion.
- **Choosing libraries** — evaluating NuGet packages, licensing changes (note commercial licensing shifts in popular OSS libraries; check current status).
- **Learning paths & project templates** for beginners (Tim Corey–style practical guidance).

---

## 5. Cross-Cutting Concerns for Every Skill

Each skill should address, where relevant:
- **Testability** — how to test code written following the guidance.
- **Performance** — notable costs or optimizations.
- **Security** — related risks.
- **Observability** — logging/tracing hooks.
- **AOT/trimming compatibility** and **cloud-native** considerations.
- **Version differences** — .NET Framework vs. .NET 8 vs. .NET 10.

---

## 6. Community Voices and Their Focus Areas

Use these as **research starting points** to find well-regarded guidance for each topic. The summaries below describe general areas of expertise; the agent must confirm specific positions from the person's own publications before attributing them.

| Person | Primary focus areas | Likely relevant skills |
|---|---|---|
| **Zoran Horvat** | Object-oriented design, DDD, functional programming in C#, refactoring, making illegal states unrepresentable, design-patterns critique, Pluralsight/YouTube teaching | Rich domain models, functional C#, refactoring, design patterns, value objects |
| **Milan Jovanović** | Clean Architecture, modular monolith, vertical slices, CQRS, EF Core, outbox pattern, Result pattern, .NET weekly newsletter/YouTube | Architecture styles, modular monolith, CQRS, EF Core, API design, messaging |
| **Jimmy Bogard** | Vertical Slice Architecture, CQRS, MediatR and AutoMapper (creator), DDD, "Contoso University" samples, distributed systems blog | Vertical slice, mediator/CQRS, mapping, domain-driven design, testing |
| **Jon Skeet** | C# language semantics, *C# in Depth*, Stack Overflow, Noda Time, date/time, API design, async internals | Modern C#, date/time, generics, LINQ, async fundamentals, API design |
| **Marc Gravell** | Performance, serialization (protobuf-net), Dapper, StackExchange.Redis, Pipelines, low-allocation code, Stack Overflow engineering | Performance, Dapper, Redis/caching, memory/spans, serialization |
| **Stephen Cleary** | Async/await, concurrency, *Concurrency in C# Cookbook*, `AsyncEx`, avoiding blocking/deadlocks, ASP.NET async guidance | Async & concurrency, background processing, cancellation, synchronization |
| **Jeremy D. Miller** | Marten, Wolverine, Lamar, StructureMap, Alba, event sourcing, "critter stack", low-ceremony messaging/CQRS, testing | Event sourcing, messaging, DI, integration testing, handlers/mediator alternatives |
| **Scott Hanselman** | Broad .NET advocacy, developer productivity, tooling, web, career/practice, podcasts | Tooling, developer workflow, general best-practice context |
| **Julie Lerman** | Entity Framework / EF Core (author, Pluralsight), DDD with EF Core, data access patterns, DbContext practices | EF Core fundamentals/modeling, DDD persistence, repository debate |
| **Tim Corey** | Practical C#/.NET teaching, beginner-to-professional pathways, Blazor, SQL, clean code basics, application structure | Beginner foundations, project structure, testing basics, learning paths |

### 6.1 Additional voices worth consulting (non-exhaustive)
- **Nick Chapsas** — modern C#/.NET performance and feature walkthroughs.
- **David Fowler & Damian Edwards** — ASP.NET Core internals, Minimal APIs, async/DI guidance (David Fowler's public async and DI guidance documents).
- **Stephen Toub** — .NET performance blog posts (annual "Performance Improvements in .NET").
- **Andrew Lock** — ASP.NET Core deep dives (*ASP.NET Core in Action*).
- **Steve "Ardalis" Smith** — Clean Architecture templates, specification pattern, DDD.
- **Mark Seemann** — Dependency Injection, functional architecture, "Code That Fits in Your Head".
- **Scott Wlaschin** (F#) — domain modeling made functional; ideas map to C# Result/Option patterns.
- **Steve Gordon, Khalid Abuhakmeh, Gui Rodrigues (Gui Ferreira), Derek Comartin (CodeOpinion), Kevin Dockx, Oren Eini (Ayende), Andrew Arnott, Mads Torgersen** — various areas (EF/HTTP, EF/tooling, distributed patterns, API security, RavenDB, language design).
- **Official sources** — Microsoft Learn, .NET blog, `dotnet/runtime`, `dotnet/aspnetcore`, `dotnet/efcore`, C# language proposals (`dotnet/csharplang`), Framework Design Guidelines.

> **Attribution rule:** When a skill reflects an idea associated with a person, cite it as "Idea attributed to X — see [title, URL]". If the agent cannot find a source, it must describe the idea generically and omit the name.

---

## 7. Research & Verification Procedure for the Agent

For each skill:
1. **Gather** 3–6 sources: at least one official doc, and at least one community source from §6 where relevant.
2. **Check currency** — publication date, applicable .NET version, any later retractions or changes of stance by the author.
3. **Reconcile conflicts** — where authors disagree, document both views in the "Decision guide" with criteria for choosing.
4. **Verify code** — compile or review samples against the target SDK if tools are available.
5. **Record sources** in the skill's "Sources" section with title, author, and URL.
6. **Flag uncertainty** instead of guessing.

### 7.1 Known contested topics (document both sides)
- Repository pattern on top of EF Core.
- MediatR / mediator libraries (including licensing changes) vs. direct handlers vs. Wolverine.
- Clean Architecture layering vs. Vertical Slice.
- AutoMapper-style mapping vs. manual/source-generated mapping.
- Exceptions vs. `Result<T>` for expected failures.
- Mocking frameworks vs. fakes/real dependencies in tests.
- Microservices vs. modular monolith as the default starting point.
- Strict DDD vs. pragmatic CRUD for simple domains.
- `ConfigureAwait(false)` guidance in modern ASP.NET Core vs. library code.
- In-memory EF provider vs. real database tests.

---

## 8. Skill Collection Organization

Recommended layout:

```
dotnet-skills/
├── README.md                    # index of all skills + how to choose
├── language/
│   ├── csharp-modern-features/SKILL.md
│   ├── csharp-async-await/SKILL.md
│   └── ...
├── patterns/
├── architecture/
├── data/
├── web/
├── testing/
├── tooling-devops/
└── practice/
```

Guidelines:
- One folder per skill, name in kebab-case with a `dotnet-` or `csharp-` prefix where ambiguous.
- Provide an **index skill** (router) listing skills, one-line purposes, and which to load for common tasks.
- Avoid circular dependencies; "see also" links only.
- Provide **bundles** (e.g., "Web API starter" = API design + EF Core + auth + testing) as lists of skill names, not duplicated content.
- Optional shared reference files (e.g., glossary, version matrix) stored once and linked.

---

## 9. Quality Criteria (Acceptance Checklist)

A skill is complete when:
- [ ] Frontmatter has unique `name` and a `description` stating what + when.
- [ ] Scope is single-topic; adjacent topics are linked, not duplicated.
- [ ] Defaults are stated clearly, with trade-offs and exceptions.
- [ ] Contains at least one good and one bad code example (where code applies).
- [ ] Lists anti-patterns and a review checklist.
- [ ] Targets and states the .NET/C# version and "last verified" date.
- [ ] Sources cited; attributions are verifiable; no copied text.
- [ ] No secrets or proprietary data.
- [ ] Length is appropriate for loading into agent context.

---

## 10. Suggested Authoring Order

1. **Foundation:** modern C#, nullable reference types, async/await, error handling, DI, configuration.
2. **Data:** EF Core fundamentals → performance → modeling → migrations.
3. **Web:** ASP.NET Core pipeline, API design, auth, logging/observability.
4. **Testing:** strategy, unit, integration (Testcontainers).
5. **Patterns & domain:** SOLID, DDD tactical, rich models, Result pattern, CQRS/mediator.
6. **Architecture:** style selection, vertical slice, modular monolith, messaging/outbox, resilience, caching.
7. **Advanced:** performance/memory, event sourcing, multi-tenancy, Aspire, AOT.
8. **Operations & practice:** CI/CD, containers, security, upgrades, code review.

---

## 11. Maintenance

- Re-verify skills with each major .NET release (annually in November) and when major libraries change licenses or APIs.
- Keep a changelog per skill (`Last verified`, version targeted).
- Deprecate rather than silently delete skills; point to replacements.

---

## 12. Out of Scope for This Document

- Writing the actual skill content.
- Reproducing copyrighted course material or articles.
- Choosing a single "correct" architecture; the skills should guide decisions, not mandate one stack.
