# .NET & C# Skills Collection — Architecture Sub-Blueprint

Expands §4.3 of `dotnet-skills-blueprint.md`. Input for an AI agent authoring the **architecture-area skills**. It defines the skill set, per-skill scope, key content points, contested topics, pitfalls, and sources. It does not contain the skills themselves. Follow the template, naming, and registry rules in the main blueprint and the router document (area prefix: `arch`).

Target: .NET 10 LTS / C# 14 (note .NET 8 differences). Verify every version-specific or library-specific claim (APIs, licensing, status) against official docs and the library repositories before writing it.

---

## 1. Area Principles

1. **Architecture is a set of trade-offs, not a template.** Every skill states the forces, the default, and the conditions under which the default is wrong.
2. **Start simple, evolve deliberately.** Prefer the least complex structure that meets current needs; show how to move to the next level (e.g., monolith → modular monolith → services).
3. **Boundaries over layers.** Emphasize explicit boundaries (modules, slices, contexts) and their public contracts.
4. **Make decisions visible.** Teach ADRs and architectural fitness tests so decisions survive turnover.
5. **Distributed systems cost.** Any skill that introduces a network hop must cover failure, idempotency, latency, and observability.
6. **Represent the community fairly.** Many topics are contested among the named voices; document each position with its criteria, never as a flat rule.
7. **Pragmatic .NET fit.** Use concrete .NET mechanisms (Minimal APIs, `BackgroundService`, `HybridCache`, Aspire, `Microsoft.Extensions.Resilience`) rather than abstract theory.

---

## 2. Skill Set Overview

| # | Skill name (proposed) | Depends on | Primary voices / sources to consult |
|---|---|---|---|
| 1 | `dotnet-arch-style-selection` | — | Milan Jovanović, Jimmy Bogard, Derek Comartin, Mark Seemann, Martin Fowler |
| 2 | `dotnet-arch-layered-clean-onion-hexagonal` | 1 | Steve "Ardalis" Smith, Milan Jovanović, Jason Taylor, Robert C. Martin, Alistair Cockburn |
| 3 | `dotnet-arch-vertical-slice` | 1 | Jimmy Bogard, Milan Jovanović, Derek Comartin |
| 4 | `dotnet-arch-modular-monolith` | 1 | Milan Jovanović, Kamil Grzybek, Derek Comartin, Simon Brown |
| 5 | `dotnet-arch-microservices` | 1 | Chris Richardson, Sam Newman, Microsoft .NET Microservices guide, Derek Comartin |
| 6 | `dotnet-arch-messaging-event-driven` | 5 | Jeremy D. Miller, Chris Patterson (MassTransit), Particular/NServiceBus docs, Derek Comartin, Gregor Hohpe |
| 7 | `dotnet-arch-cqrs-mediator` | 1 | Jimmy Bogard, Milan Jovanović, Jeremy D. Miller, Greg Young |
| 8 | `dotnet-arch-event-sourcing` | 6, 7 | Jeremy D. Miller (Marten), Greg Young, Oskar Dudycz, Derek Comartin |
| 9 | `dotnet-arch-sagas-process-managers` | 6 | Jeremy D. Miller, Chris Patterson, Particular, Chris Richardson |
| 10 | `dotnet-arch-api-design` | — | Microsoft Learn, David Fowler/Damian Edwards, Milan Jovanović, Kevin Dockx, Andrew Lock |
| 11 | `dotnet-arch-grpc-graphql-realtime` | 10 | Microsoft Learn, Chillicream (HotChocolate), SignalR docs, Kevin Dockx |
| 12 | `dotnet-arch-resilience` | — | Polly docs (Dylan Reisenberger, Martin Costello), Microsoft Learn, Microsoft.Extensions.Resilience |
| 13 | `dotnet-arch-caching` (canonical; data skill links here or vice versa — one owner only) | — | Microsoft Learn (HybridCache), Marc Gravell, Stephen Toub |
| 14 | `dotnet-arch-background-processing` | — | Stephen Cleary, Microsoft Learn, Hangfire/Quartz docs, Jeremy D. Miller |
| 15 | `dotnet-arch-aspire-cloud-native` | — | Microsoft Learn (.NET Aspire), David Fowler, Damian Edwards, Twelve-Factor App |
| 16 | `dotnet-arch-observability` (cross-links web) | — | OpenTelemetry docs, Microsoft Learn, Andrew Lock |
| 17 | `dotnet-arch-ddd-strategic-integration` | 1 | Eric Evans, Vaughn Vernon, Zoran Horvat, Julie Lerman, Jimmy Bogard |
| 18 | `dotnet-arch-decisions-fitness-tests` | — | Michael Nygard (ADRs), Neal Ford (*Building Evolutionary Architectures*), NetArchTest/ArchUnitNET docs |
| 19 | `dotnet-arch-multi-tenant-saas` | 1, 4 | Microsoft Azure Architecture Center, Milan Jovanović |
| 20 | `dotnet-arch-migration-strangler` | 1 | Martin Fowler (Strangler Fig), YARP docs, Microsoft Learn |

Notes:
- Skill 13 shares the topic with the data area; the registry must record a single canonical owner and one pointer.
- Skill 16 shares scope with the web observability skill; keep one canonical owner.
- Event sourcing details for Marten may live in the data area (`dotnet-data-event-store-marten`); this skill covers the pattern and decision criteria and links to it.

---

## 3. Per-Skill Specifications

Each spec lists: **Scope**, **Core guidance topics**, **Decision guide**, **Pitfalls**, **Examples to include**, **Review checklist items**.

### 3.1 `dotnet-arch-style-selection`
- **Scope:** choosing an overall style for a new or evolving system. A router-like decision skill; it does not teach each style in depth.
- **Core topics:** quality attributes and drivers (team size, deployment independence, scale profile, domain complexity, compliance, time to market); style options (simple layered/CRUD, Clean/Onion/Hexagonal, Vertical Slice, modular monolith, microservices, serverless, event-driven); "monolith first" and its critiques; Conway's Law; cost of distribution; mapping styles to team structures; hybrid approaches (modular monolith with vertical slices inside modules); evolutionary paths.
- **Decision guide:** a decision matrix with weighted criteria; early-stage product vs. established enterprise; small team vs. many teams.
- **Pitfalls:** resume-driven architecture; microservices too early; layering for its own sake; copying a template's structure without needing it.
- **Examples:** two worked scenarios (small internal CRUD app; multi-team SaaS) with the chosen style and reasoning; an ADR for the decision.
- **Review checklist:** drivers listed; alternatives considered; reversibility assessed; decision recorded.

### 3.2 `dotnet-arch-layered-clean-onion-hexagonal`
- **Scope:** layer-based and ports-and-adapters styles, including Clean Architecture.
- **Core topics:** the dependency rule; domain/application/infrastructure/presentation roles; ports and adapters; where EF Core, validation, and mapping live; project structure and references; pragmatic variants (fewer projects, folders instead of assemblies); common templates and their trade-offs; criticisms (ceremony, anemic layers, pass-through code); testing implications.
- **Decision guide:** Clean vs. vertical slice vs. plain layered; project-per-layer vs. folders; how many abstractions are justified.
- **Pitfalls:** abstracting the ORM "in case we switch"; pass-through services; domain layer depending on infrastructure types; too many projects for tiny apps; leaky `IQueryable`.
- **Examples:** a minimal solution layout with allowed references; a use-case/handler with ports; an architecture test enforcing the dependency rule.
- **Contested:** represent Ardalis/Jovanović (Clean) and Bogard (slice-leaning critique) fairly.

### 3.3 `dotnet-arch-vertical-slice`
- **Scope:** organizing by feature/use case.
- **Core topics:** slice anatomy (endpoint, request/response, handler, validation, data access); "minimize coupling between slices, maximize coupling within a slice"; feature folders; shared kernel and cross-cutting concerns; per-slice choice of data access; handling reuse without premature abstraction; refactoring from fat handlers to domain model when logic grows; testing a slice end-to-end; relationship with CQRS and mediator libraries; slice-level validation and authorization; endpoint registration conventions.
- **Decision guide:** direct handlers vs. mediator library vs. Wolverine-style conventions; when to extract shared code.
- **Pitfalls:** copy-paste divergence without intent; shared "common" dumping ground; slices calling each other directly; business logic stuck in handlers forever.
- **Examples:** a feature folder with a minimal endpoint and handler; sharing via a domain method vs. shared service.

### 3.4 `dotnet-arch-modular-monolith`
- **Scope:** a single deployable with strong internal module boundaries.
- **Core topics:** module = business capability aligned to a bounded context; public contract (API/integration events) vs. internal implementation; enforcing encapsulation (`internal`, separate assemblies, architecture tests); data isolation (schema per module, separate `DbContext` per module, no cross-module joins); inter-module communication (direct in-process API, in-memory events, outbox for reliability); shared kernel minimization; module registration and DI; module-level migrations; transaction boundaries across modules; testing modules in isolation; path to extracting a module into a service.
- **Decision guide:** synchronous call vs. event between modules; shared database vs. schema-per-module; one `DbContext` vs. many.
- **Pitfalls:** shared database tables across modules; "modules" that are just folders with no enforcement; chatty module-to-module calls; circular module dependencies; distributed-monolith behavior inside a single process.
- **Examples:** module public interface and registration; integration event handled by another module; architecture test forbidding internal access.

### 3.5 `dotnet-arch-microservices`
- **Scope:** decomposing into independently deployable services and living with distribution.
- **Core topics:** service boundaries from business capabilities; database per service; synchronous vs. asynchronous communication; API gateways/BFF (YARP); service discovery; consistency (eventual consistency, idempotency, sagas — link); versioning of contracts; shared libraries pitfalls; distributed tracing and correlation; deployment and ownership; testing (contract tests, consumer-driven); the cost model; data duplication and read models.
- **Decision guide:** when microservices are justified; sync vs. async; orchestration vs. choreography.
- **Pitfalls:** distributed monolith; shared database; synchronous call chains; no idempotency; missing observability; too-fine granularity.
- **Examples:** two services communicating through an integration event; a YARP gateway route; a correlation-id propagation snippet.

### 3.6 `dotnet-arch-messaging-event-driven`
- **Scope:** asynchronous messaging and event-driven design in .NET.
- **Core topics:** commands vs. events vs. queries; message design (naming, versioning, schema evolution, envelope metadata); brokers (Azure Service Bus, RabbitMQ, Kafka basics, in-memory); library comparison (Wolverine, MassTransit, NServiceBus, plain SDKs — include **current licensing/commercial status, verified**); delivery guarantees (at-least-once; exactly-once myths); idempotent consumers; transactional outbox/inbox (link `dotnet-data-outbox-integration`); retries, dead-letter queues, poison messages; ordering and partitioning; competing consumers; backpressure; testing messaging; observability (trace propagation through messages).
- **Decision guide:** library vs. raw SDK; queue vs. topic vs. stream; choreography vs. orchestration.
- **Pitfalls:** treating messages as RPC; non-idempotent handlers; large payloads; breaking schema changes; unbounded retries; losing trace context.
- **Examples:** an idempotent handler; an integration event contract with versioning; retry/dead-letter configuration.

### 3.7 `dotnet-arch-cqrs-mediator`
- **Scope:** command/query separation and in-process mediation.
- **Core topics:** CQS vs. CQRS levels (same DB vs. separate read models); command and query handlers; pipeline behaviors (validation, logging, transactions, caching); mediator library landscape (MediatR, alternatives, source-generated mediators, Wolverine's conventions, hand-rolled) **with current licensing status verified**; handler naming and granularity; returning results (Result pattern, link `csharp-error-handling`); read models via Dapper/projections; notifications/domain events; avoiding hidden coupling and indirection.
- **Decision guide:** use a mediator at all? direct handler injection vs. library; separate read store or not.
- **Pitfalls:** mediator as a service locator; handlers calling handlers; one giant behavior pipeline; CQRS everywhere including trivial CRUD; leaking entities to the UI.
- **Contested:** document the "is a mediator worth it" debate with criteria; no flat verdict.

### 3.8 `dotnet-arch-event-sourcing`
- **Scope:** persisting state as an event stream.
- **Core topics:** when it fits (audit, temporal queries, complex workflows) and when it does not; events as facts, naming, granularity; aggregates and streams; optimistic concurrency on streams; projections (inline, async, live) and rebuilds; snapshots; event versioning and upcasting; GDPR/deletion challenges (crypto-shredding); eventual consistency for read models; tooling (Marten, EventStoreDB/Kurrent, custom on SQL — compare); testing with given/when/then; operational concerns (replay time, schema evolution).
- **Decision guide:** event sourcing vs. audit log vs. CRUD plus outbox.
- **Pitfalls:** event sourcing as default; leaking internal state into public events; unbounded streams; non-deterministic projections; modeling CRUD events (`Updated`).
- **Note:** coordinate with `dotnet-data-event-store-marten`; keep tool specifics there.

### 3.9 `dotnet-arch-sagas-process-managers`
- **Scope:** long-running business processes across steps or services.
- **Core topics:** saga vs. distributed transaction; orchestration vs. choreography; state machines; compensation; timeouts and deadlines; correlation; idempotency; persistence of saga state; library support (Wolverine sagas, MassTransit state machines, NServiceBus sagas); observability of in-flight processes; testing.
- **Pitfalls:** hidden compensations; missing timeouts; saga state without versioning; tight coupling through orchestrator.

### 3.10 `dotnet-arch-api-design`
- **Scope:** designing HTTP APIs in ASP.NET Core (coordinate with the web-area pipeline skill; this skill owns API contract design).
- **Core topics:** Minimal APIs vs. controllers (criteria); resource modeling and REST pragmatics; routing groups and endpoint filters; request/response DTOs and versioning strategies (URL/header/media type; `Asp.Versioning`); errors with `ProblemDetails` (RFC 9457) and `IExceptionHandler`; pagination, filtering, sorting; idempotency keys; concurrency with ETags; long-running operations (202 + status resource); OpenAPI generation (built-in OpenAPI support in recent versions — verify) and Scalar/Swagger UI; backward compatibility rules; rate limiting; HTTP caching headers; file upload/streaming; API security hooks (link auth skills); API governance and consistency guidelines.
- **Decision guide:** Minimal API vs. controllers; REST vs. RPC-style; URL vs. header versioning.
- **Pitfalls:** exposing entities; breaking changes without version; 200 with error bodies; chatty endpoints; inconsistent errors; unbounded collections.
- **Examples:** endpoint group with validation and ProblemDetails; paging contract; versioned endpoint.

### 3.11 `dotnet-arch-grpc-graphql-realtime`
- **Scope:** choosing and using non-REST protocols.
- **Core topics:** gRPC (contract-first, streaming types, deadlines, interceptors, gRPC-Web, JSON transcoding, versioning of protos); GraphQL with HotChocolate (schema design, N+1 and DataLoader, authorization, cost limiting, when it helps); SignalR (hubs, scale-out with backplane/Azure SignalR, auth, reconnection); Server-Sent Events and WebSockets; webhooks.
- **Decision guide:** REST vs. gRPC vs. GraphQL vs. SignalR/SSE by consumer type and interaction pattern.
- **Pitfalls:** GraphQL query complexity attacks; gRPC without deadlines; SignalR state in memory with multiple instances.

### 3.12 `dotnet-arch-resilience`
- **Scope:** surviving failure of dependencies.
- **Core topics:** `Microsoft.Extensions.Resilience`/`Http.Resilience` and Polly v8 pipelines; timeouts (per-attempt, total); retries with exponential backoff and jitter; circuit breaker; bulkhead/rate limiter; hedging; fallback; standard resilience handler on `HttpClient`; idempotency prerequisite for retries; retry storms and budgets; combining with messaging retries; health checks and readiness; graceful degradation; chaos testing (Simmy/chaos strategies); metrics for resilience events.
- **Decision guide:** which strategies per dependency type; where to put retries (client vs. gateway vs. message layer).
- **Pitfalls:** retrying non-idempotent calls; nested retries multiplying; no timeouts; retries on 4xx; swallowing circuit-open errors.
- **Examples:** standard handler configuration; custom pipeline.

### 3.13 `dotnet-arch-caching`
- **Scope:** caching strategy at architecture level (canonical owner; the data caching skill links here, or reverse — decide once in the registry).
- **Core topics:** cache-aside, read-through, write-through; `IMemoryCache`, `IDistributedCache`, `HybridCache` (stampede protection, L1/L2, tags — verify), output caching, response caching, CDN/edge; key design, expiration, invalidation, versioned keys; cache stampede; consistency vs. staleness budgets; multi-instance behavior; Redis operational concerns; cache and multi-tenancy; when not to cache.
- **Pitfalls:** no invalidation plan; caching per-user data under shared keys; unbounded memory; caching failures.

### 3.14 `dotnet-arch-background-processing`
- **Scope:** work outside the request path.
- **Core topics:** `BackgroundService`/`IHostedService` lifecycle and graceful shutdown; `Channel<T>` producer/consumer queues; scoped services inside singletons (`IServiceScopeFactory`); `PeriodicTimer`; exception handling that doesn't crash the host; job schedulers (Hangfire, Quartz.NET, Wolverine/MassTransit scheduling, Azure Functions/Container Apps jobs) with trade-offs; distributed locking and leader election; idempotent jobs; durable vs. in-memory queues; cancellation and shutdown time limits; multi-instance duplicates; monitoring.
- **Pitfalls:** fire-and-forget `Task.Run` in controllers; in-memory queues losing work; long jobs without cancellation; running scheduled jobs on every instance.
- **Note:** defer async/concurrency language details to `csharp-async-await`.

### 3.15 `dotnet-arch-aspire-cloud-native`
- **Scope:** cloud-native application composition with .NET Aspire and related practices.
- **Core topics:** app model (AppHost, resources, references); service discovery; service defaults (telemetry, health, resilience); local dev experience and dashboard; integrations/components for databases, caches, brokers; deployment options (Azure Container Apps, Kubernetes manifests, publishers — verify current state); configuration and secrets; twelve-factor principles; health checks (liveness vs. readiness); graceful shutdown; containers basics (link ops skills); testing with Aspire (distributed application testing).
- **Decision guide:** Aspire vs. Docker Compose vs. manual orchestration.
- **Pitfalls:** treating the AppHost as a production deployment definition without verification; hidden environment coupling; ignoring readiness checks.

### 3.16 `dotnet-arch-observability`
- **Scope:** architecture-level observability design (coordinate with web skill that owns `ILogger` specifics).
- **Core topics:** logs/metrics/traces; OpenTelemetry for .NET (`ActivitySource`, `Meter`); context propagation across HTTP and messaging; correlation IDs; sampling; structured logging conventions; SLIs/SLOs and alerting basics; dashboards; health vs. metrics; PII in telemetry; cost control; exporting to OTLP backends.
- **Pitfalls:** unbounded cardinality metrics; logging sensitive data; no propagation through queues.

### 3.17 `dotnet-arch-ddd-strategic-integration`
- **Scope:** strategic DDD applied to system structure (tactical patterns live in the pattern area).
- **Core topics:** bounded contexts, ubiquitous language, context maps (customer/supplier, conformist, anti-corruption layer, open host service, published language, shared kernel); event storming as discovery; aligning contexts to modules/services/teams; integration styles per relationship; ACL implementation in .NET; subdomain types (core/supporting/generic) driving investment.
- **Decision guide:** where to invest in rich modeling vs. buy/generic solutions.
- **Pitfalls:** one model for everything; ACL omitted when integrating legacy; bounded context = microservice assumption.

### 3.18 `dotnet-arch-decisions-fitness-tests`
- **Scope:** recording and enforcing architecture.
- **Core topics:** ADR format and lifecycle (status, context, decision, consequences); lightweight governance; architectural fitness functions; NetArchTest/ArchUnitNET tests for dependency rules, naming, module encapsulation; analyzers and `Directory.Build.props` guardrails; dependency graph checks; documenting with C4 model; keeping docs next to code.
- **Pitfalls:** ADRs never revisited; tests that are too brittle; over-restricting.
- **Examples:** an ADR template; three fitness tests (layer dependency, module isolation, no `DateTime.Now`).

### 3.19 `dotnet-arch-multi-tenant-saas`
- **Scope:** architecture-level SaaS concerns (data isolation details live in `dotnet-data-multi-tenancy`).
- **Core topics:** tenancy models and trade-offs; tenant identification and propagation through requests, messages, and jobs; per-tenant configuration and feature flags; noisy-neighbor controls (rate limiting, quotas); tenant onboarding/offboarding; deployment stamps; billing/metering hooks; tenant-aware caching and observability.
- **Pitfalls:** tenant context lost in background work; shared caches without tenant keys; manual tenant filtering scattered in code.

### 3.20 `dotnet-arch-migration-strangler`
- **Scope:** incrementally replacing or modernizing a legacy system (complements `legacy-modernization` bundle and the ops upgrade skill).
- **Core topics:** strangler fig with YARP; anti-corruption layers; branch by abstraction; parallel run and shadow traffic; data synchronization strategies; extracting a module/service from a monolith; feature toggles; risk management and rollback; measuring progress.
- **Pitfalls:** big-bang rewrites; dual-write drift; never decommissioning the old path.

---

## 4. Cross-Cutting Content Requirements for Every Architecture Skill

- **Trade-offs table:** benefits, costs, and operating conditions.
- **Reversibility:** how hard it is to undo this choice.
- **Failure modes:** what breaks and how it presents.
- **Testing strategy:** how to verify the architecture works (integration, contract, architecture tests).
- **Observability hooks:** what to log/trace/measure.
- **Security notes:** trust boundaries, authN/authZ propagation, secrets.
- **Team/organizational fit:** team size, skills, ownership.
- **Version notes:** .NET 8 vs. 10 features, flagged "verify".
- **Library status:** license, maintenance status, and alternatives — checked on the authoring date.

---

## 5. Contested Topics in the Architecture Area (document all sides)

| Topic | Positions to represent | Deciding criteria |
|---|---|---|
| Clean Architecture vs. Vertical Slice | Layer purity and replaceability vs. cohesion by feature | Domain complexity, team familiarity, change patterns |
| Modular monolith vs. microservices as default | Start modular, extract later vs. services early | Team count, deployment independence, ops maturity |
| Mediator libraries | Decoupling/pipelines vs. indirection and licensing | Cross-cutting needs, team preference, alternatives |
| CQRS everywhere vs. selectively | Uniform structure vs. complexity | Read/write asymmetry |
| Event sourcing adoption | Auditability vs. complexity | Business need for history |
| Choreography vs. orchestration | Loose coupling vs. visibility | Process complexity, ownership |
| Minimal APIs vs. controllers | Lightweight vs. conventions/filters | Team, features needed, API size |
| Abstracting infrastructure (ports) | Replaceability and testing vs. YAGNI | Likelihood of change, test approach |
| Shared libraries across services | Reuse vs. coupling | Contract stability |
| Message library choice | Open-source vs. commercial vs. raw SDK | Budget, features, support |
| GraphQL vs. REST | Client flexibility vs. caching/simplicity | Consumer diversity |
| Aspire as deployment definition | Productivity vs. lock-in/maturity | Hosting target |
| In-process events vs. outbox | Simplicity vs. reliability | Consistency requirements |

---

## 6. Sources to Research (starting points)

- **Official:** Microsoft Learn architecture guides (.NET Microservices, Architecting Modern Web Apps, Azure Architecture Center), ASP.NET Core docs, .NET Aspire docs, OpenTelemetry .NET docs, `dotnet/aspnetcore`, YARP repository.
- **Community (verify attribution before using names):**
  - Jimmy Bogard — Vertical Slice Architecture, CQRS, MediatR, distributed system patterns.
  - Milan Jovanović — Clean Architecture, modular monolith, CQRS, outbox, API design.
  - Jeremy D. Miller — Wolverine, Marten, messaging, event sourcing, low-ceremony handlers.
  - Zoran Horvat — domain design, boundary and dependency reasoning.
  - Derek Comartin (CodeOpinion) — messaging, distributed patterns, modular monolith.
  - Steve "Ardalis" Smith, Kamil Grzybek, Oskar Dudycz, Mark Seemann, Andrew Lock, Kevin Dockx, David Fowler.
- **Books and patterns:** *Domain-Driven Design* (Evans), *Implementing DDD* (Vernon), *Building Microservices* (Newman), *Microservices Patterns* (Richardson), *Enterprise Integration Patterns* (Hohpe/Woolf), *Building Evolutionary Architectures* (Ford et al.), *Fundamentals of Software Architecture* (Richards/Ford), microservices.io, C4 model.

---

## 7. Authoring Order for the Architecture Area

1. `style-selection` → `decisions-fitness-tests`
2. `layered-clean-onion-hexagonal` → `vertical-slice` → `ddd-strategic-integration`
3. `api-design` → `resilience` → `caching` → `observability`
4. `cqrs-mediator` → `background-processing`
5. `modular-monolith` → `messaging-event-driven` → `sagas-process-managers`
6. `microservices` → `migration-strangler`
7. `event-sourcing` → `grpc-graphql-realtime` → `aspire-cloud-native` → `multi-tenant-saas`

---

## 8. Bundle Mapping for Architecture Skills

(Names must resolve against the registry.)

| Bundle | Architecture skills included |
|---|---|
| clean-or-slice-new-solution | style-selection, layered-clean-onion-hexagonal, vertical-slice, modular-monolith, decisions-fitness-tests |
| modular-monolith | modular-monolith, vertical-slice, messaging-event-driven, decisions-fitness-tests |
| cqrs-and-messaging | cqrs-mediator, messaging-event-driven, sagas-process-managers, resilience, background-processing, event-sourcing (optional) |
| web-api-starter | api-design, resilience (optional), observability |
| web-api-secure | api-design (rate limiting, errors), observability |
| cloud-native-deploy | aspire-cloud-native, resilience, observability, caching |
| domain-modeling-ddd | ddd-strategic-integration |
| legacy-modernization | migration-strangler, style-selection |
| high-performance-dotnet | caching |

---

## 9. Router Keywords (seed list)

`architecture`, `Clean Architecture`, `Onion`, `Hexagonal`, `ports and adapters`, `vertical slice`, `feature folder`, `modular monolith`, `module boundary`, `microservices`, `distributed monolith`, `bounded context`, `context map`, `anti-corruption layer`, `CQRS`, `MediatR`, `mediator`, `pipeline behavior`, `Wolverine`, `MassTransit`, `NServiceBus`, `message bus`, `Service Bus`, `RabbitMQ`, `Kafka`, `outbox`, `saga`, `event sourcing`, `projection`, `Marten`, `Minimal API`, `controller`, `API versioning`, `ProblemDetails`, `OpenAPI`, `gRPC`, `GraphQL`, `HotChocolate`, `SignalR`, `Polly`, `retry`, `circuit breaker`, `HybridCache`, `BackgroundService`, `Hangfire`, `Quartz`, `Aspire`, `OpenTelemetry`, `ADR`, `NetArchTest`, `strangler`, `YARP`, `multi-tenant`, `SaaS`.

---

## 10. Overlap Ownership Map (avoid duplicate content)

| Topic | Canonical owner | Pointer from |
|---|---|---|
| Caching | `dotnet-arch-caching` | data caching/performance skills |
| Outbox/inbox | `dotnet-data-outbox-integration` | messaging, modular monolith, microservices |
| Event store (Marten specifics) | `dotnet-data-event-store-marten` | event sourcing |
| Multi-tenant data isolation | `dotnet-data-multi-tenancy` | multi-tenant SaaS |
| Async/concurrency language details | `csharp-async-await` | background processing |
| Result/exception handling | `csharp-error-handling` | CQRS/mediator, API design |
| Logging APIs (`ILogger`) | web observability skill | arch observability |
| Tactical DDD | pattern-area DDD skill | strategic integration, DDD persistence |
| Containers/CI/CD | ops skills | Aspire/cloud-native |
| Auth implementation | web authn/authz skill | API design, microservices |

---

## 11. Acceptance Checklist (Architecture Area)

- [ ] Each skill has frontmatter, scope, trade-offs/decision guide, pitfalls, examples, checklist, sources.
- [ ] Every contested topic in §5 appears in at least one skill's decision guide, with criteria rather than a verdict.
- [ ] Every skill that introduces a network boundary covers idempotency, failure modes, and observability.
- [ ] Library claims (licensing, maintenance, features) are checked and dated.
- [ ] Overlap ownership (§10) is reflected in the registry; no duplicated guidance.
- [ ] Each skill states reversibility and team-fit considerations.
- [ ] Examples include at least one architecture/fitness test where enforcement is possible.
- [ ] Router keywords and registry metadata supplied for every skill.
