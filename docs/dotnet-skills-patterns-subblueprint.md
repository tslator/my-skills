# .NET & C# Skills Collection — Design Patterns & Principles Sub-Blueprint

Expands §4.2 of `dotnet-skills-blueprint.md`. Input for an AI agent authoring the **pattern-area skills**. It defines the skill set, per-skill scope, key content points, contested topics, pitfalls, and sources. It does not contain the skills themselves. Follow the template, naming, and registry rules in the main blueprint and router document (area prefix: `pattern`).

Target: .NET 10 LTS / C# 14 (note .NET 8 differences). Verify every library-specific claim (APIs, licensing, maintenance status) against official docs and repositories before writing it.

---

## 1. Area Principles

1. **Patterns solve problems; name the problem first.** Each skill opens with the forces/problem, then the pattern, then the cost.
2. **Prefer language and framework features over ceremony.** Many GoF patterns are a delegate, a record, a DI registration, or a `switch` expression in modern C#. Say so.
3. **Pragmatism over purity.** State when a pattern is overkill (simple CRUD, small apps) and what to do instead.
4. **Every pattern has a cost.** Include indirection, testability, cognitive load, and reversibility.
5. **Show the smell that motivates the pattern** (link `csharp-refactoring-and-code-smells`), and the refactoring path toward it.
6. **Represent experts fairly.** Zoran Horvat, Jimmy Bogard, Mark Seemann, Jeremy D. Miller, Julie Lerman, and others differ on several topics (see §5); capture criteria, not a flat verdict, and verify attributions.
7. **Compile-checked examples** in neutral domains (Orders, Customers, Invoices).

---

## 2. Skill Set Overview

| # | Skill name (proposed) | Depends on | Primary voices / sources to consult |
|---|---|---|---|
| 1 | `dotnet-pattern-solid-pragmatic` | — | Zoran Horvat, Jimmy Bogard, Mark Seemann, Robert C. Martin, Microsoft Learn |
| 2 | `dotnet-pattern-dependency-injection` | 1 | Mark Seemann, Microsoft Learn, Andrew Lock, David Fowler (DI guidance), Jeremy D. Miller (Lamar) |
| 3 | `dotnet-pattern-gof-in-modern-dotnet` | 1 | Zoran Horvat, Gang of Four, Microsoft Learn, Nick Chapsas |
| 4 | `dotnet-pattern-ddd-tactical` | 1 | Eric Evans, Vaughn Vernon, Julie Lerman, Zoran Horvat, Vladimir Khorikov, Jimmy Bogard |
| 5 | `dotnet-pattern-rich-domain-model` | 4 | Zoran Horvat, Scott Wlaschin, Vladimir Khorikov, Martin Fowler (anemic model) |
| 6 | `dotnet-pattern-value-objects-strong-typing` | 5 | Zoran Horvat, Milan Jovanović, Andrew Lock (strongly typed IDs), Scott Wlaschin |
| 7 | `dotnet-pattern-functional-csharp` | — | Zoran Horvat, Scott Wlaschin, Mark Seemann, Enrico Buonanno (*Functional Programming in C#*) |
| 8 | `dotnet-pattern-domain-events` | 4 | Jimmy Bogard, Milan Jovanović, Julie Lerman, Udi Dahan |
| 9 | `dotnet-pattern-specification-query-objects` | 4 | Steve "Ardalis" Smith, Zoran Horvat, Jimmy Bogard |
| 10 | `dotnet-pattern-validation` | — | Jeremy Skinner (FluentValidation), Microsoft Learn, Milan Jovanović, Zoran Horvat |
| 11 | `dotnet-pattern-mapping` | — | Jimmy Bogard (AutoMapper), Mapperly/Mapster docs, Milan Jovanović |
| 12 | `dotnet-pattern-options-configuration` | 2 | Microsoft Learn, Andrew Lock |
| 13 | `dotnet-pattern-factory-builder-creation` | 3 | Zoran Horvat, Microsoft Learn |
| 14 | `dotnet-pattern-decorator-pipeline-middleware` | 3 | Jimmy Bogard, Mark Seemann, Microsoft Learn (middleware) |
| 15 | `dotnet-pattern-state-machines-workflow` | 5 | Zoran Horvat, Stateless/MassTransit/Wolverine docs |
| 16 | `dotnet-pattern-anti-corruption-adapters` | 3 | Eric Evans, Alistair Cockburn, Jimmy Bogard |
| 17 | `dotnet-pattern-unit-of-work-repository-concept` (thin pointer to `dotnet-data-repository-uow-decision`) | — | See data sub-blueprint |
| 18 | `dotnet-pattern-concurrency-idempotency` | — | Chris Richardson, Derek Comartin, Jimmy Bogard |
| 19 | `dotnet-pattern-feature-flags-strategy-config` | 3 | Microsoft Learn (Feature Management), Milan Jovanović |
| 20 | `dotnet-pattern-anti-patterns-catalog` | 1 | Martin Fowler, Zoran Horvat, Steve Smith |

Notes:
- Skill 17 is a pointer; the canonical owner is the data skill. Keep it only if the router needs a pattern-area entry.
- CQRS/mediator is owned by `dotnet-arch-cqrs-mediator`; this area links to it.
- Refactoring/smells canonical owner is decided in the registry (language vs. pattern); skill 20 must not duplicate it.

---

## 3. Per-Skill Specifications

Each spec lists: **Scope**, **Core guidance topics**, **Decision guide**, **Pitfalls**, **Examples to include**, **Review checklist items**.

### 3.1 `dotnet-pattern-solid-pragmatic`
- **Scope:** SOLID as heuristics for change, not commandments.
- **Core topics:** SRP as "one reason to change" (cohesion), not "one method"; OCP via composition, strategies, and delegates; LSP and contracts (preconditions/postconditions, `NotSupportedException` smell); ISP and role interfaces (avoid header interfaces); DIP vs. dependency injection vs. inversion of control (distinct terms); composition over inheritance; Law of Demeter; tell-don't-ask; YAGNI/KISS/DRY (and the cost of the wrong abstraction); "interface per class" critique; when concrete classes are fine.
- **Decision guide:** introduce an interface only when there are multiple implementations, a boundary to isolate, or a test seam that cannot be solved otherwise.
- **Pitfalls:** interface-per-class; premature extensibility; over-fragmenting classes; DRY forcing coupling.
- **Examples:** refactor a fat service into cohesive collaborators; a delegate replacing a one-method strategy interface.

### 3.2 `dotnet-pattern-dependency-injection`
- **Scope:** using `Microsoft.Extensions.DependencyInjection` well.
- **Core topics:** composition root; constructor injection as default; lifetimes (transient/scoped/singleton) and **captive dependencies**; scope validation (`ValidateScopes`, `ValidateOnBuild`); keyed services; open generics; `IEnumerable<T>` registrations and decorators (Scrutor or manual); factories (`Func<T>`, `IServiceProvider` use cases, `ActivatorUtilities`); `IServiceScopeFactory` in singletons/background services; avoiding service locator and ambient context; disposal ownership (container disposes what it creates); too many constructor parameters as a design smell; module-based registration extension methods; testing with DI; third-party containers (Autofac, Lamar) when justified; AOT-friendliness of registrations.
- **Decision guide:** built-in vs. third-party container; constructor vs. method injection; factory vs. keyed services.
- **Pitfalls:** injecting `IServiceProvider` everywhere; singleton capturing scoped; static service access; registering `DbContext` as singleton; resolving in constructors with side effects; circular dependencies "fixed" with lazy locator.
- **Examples:** registration extension per module; a decorator registration; a `BackgroundService` creating scopes.

### 3.3 `dotnet-pattern-gof-in-modern-dotnet`
- **Scope:** which GoF patterns still matter and their modern C# forms.
- **Core topics:** a table mapping classic patterns to modern equivalents: Strategy → delegate/DI-keyed service; Template Method → composition or delegate; Observer → events, `IObservable`, channels; Iterator → `yield`/`IEnumerable`; Command → record/handler; Singleton → DI singleton (never static); Factory Method/Abstract Factory → factory delegates and DI; Builder → `with` expressions/options/fluent builders for complex construction; Decorator → DI decoration/middleware; Adapter/Facade/Proxy → typed clients, wrappers; Visitor → pattern matching (and when Visitor still helps with closed hierarchies); State → state machines; Memento, Prototype (records `with`); Chain of Responsibility → middleware/pipelines.
- **Decision guide:** choosing a pattern by the variation point; when a plain function is enough.
- **Pitfalls:** pattern-first design; Singleton with static state; Visitor over open hierarchies; Observer memory leaks.
- **Examples:** the same problem solved with a classic class hierarchy and the modern form.

### 3.4 `dotnet-pattern-ddd-tactical`
- **Scope:** tactical DDD building blocks (strategic DDD lives in `dotnet-arch-ddd-strategic-integration`).
- **Core topics:** entities (identity, lifecycle); value objects; aggregates (consistency boundary, root, small aggregates, reference by ID, invariants within one transaction); domain services; domain events (link skill 8); factories; repositories as aggregate persistence (link data decision skill); application services vs. domain services; ubiquitous language in code; invariants enforced in constructors/factory methods; avoiding setters; collections encapsulation; DDD-lite for CRUD-heavy apps; when DDD is overkill.
- **Decision guide:** full tactical DDD vs. transaction script vs. table module (Fowler's domain logic patterns) by complexity.
- **Pitfalls:** anemic entities; large aggregates; aggregates referencing each other by object; domain logic in handlers/controllers; applying DDD vocabulary without modeling.
- **Contested:** strictness of DDD, aggregate size, persistence ignorance (Lerman, Bogard, Horvat, Khorikov); verify positions.

### 3.5 `dotnet-pattern-rich-domain-model`
- **Scope:** encapsulation, invariants, and "make illegal states unrepresentable".
- **Core topics:** anemic vs. rich models (Fowler); behavior next to data; private setters/backing fields; factory methods returning `Result`; constructor validation vs. factory validation; state transitions as methods; types per state (e.g., `DraftOrder` vs. `SubmittedOrder`) vs. state enum; discriminated-union emulation (abstract records, sealed hierarchies, pattern matching; native unions status — **verify**); `Maybe`/`Option` for optionality; domain exceptions vs. results (link `csharp-error-handling`); interaction with EF Core (parameterless private ctor, backing fields; link data skills); pure domain logic and functional core/imperative shell.
- **Decision guide:** enum-state vs. type-per-state; exceptions vs. results inside the domain.
- **Pitfalls:** public setters; persistence concerns dictating shape; invariants checked only in the UI; god aggregates.
- **Examples:** order lifecycle with enforced transitions; a `Money` value object.

### 3.6 `dotnet-pattern-value-objects-strong-typing`
- **Scope:** fighting primitive obsession.
- **Core topics:** value object semantics (equality by value, immutability, validation on creation); implementation via `readonly record struct`/`record class`/custom base; strongly typed IDs (hand-written, source generators — compare options and maintenance status), JSON/EF/model-binding converters; units and money; smart enums (class-based enumerations) vs. enums; collections of value objects; performance of wrappers (structs); parsing (`IParsable<T>`, `ISpanParsable<T>`).
- **Decision guide:** which things deserve a type (invariants, confusion risk, behavior) vs. leave as primitives.
- **Pitfalls:** wrapping everything; default struct values bypassing validation; missing serialization/EF converters; leaky `Value` property usage everywhere.

### 3.7 `dotnet-pattern-functional-csharp`
- **Scope:** functional ideas applied pragmatically in C#.
- **Core topics:** pure functions and immutability; functional core/imperative shell; `Option`/`Maybe`, `Result`/`Either`; railway-oriented programming (`Map`, `Bind`, `Match`, `Ensure`, `Tap`) and its readability cost; extension-method pipelines; higher-order functions and currying (limited value in C#); pattern matching as destructuring; records and `with`; LINQ as functional tooling; library options (LanguageExt, CSharpFunctionalExtensions, ErrorOr, OneOf — **verify maintenance/licensing**) vs. hand-rolled minimal types; interplay with async (`Task<Result<T>>`); team adoption concerns.
- **Decision guide:** how far to go; full library vs. a small in-house Result.
- **Pitfalls:** half-adopted functional style; deep chains of lambdas harming debuggability; unobserved failures; mixing exceptions and results inconsistently.
- **Contested:** Horvat/Wlaschin-leaning functional design vs. conventional OO .NET; document criteria.

### 3.8 `dotnet-pattern-domain-events`
- **Scope:** modeling and dispatching events inside a domain (integration events and messaging live in architecture skills).
- **Core topics:** domain event vs. integration event; naming (past tense, business meaning); raising events from aggregates (collection on entity) and dispatching around `SaveChanges`; before-commit (same transaction) vs. after-commit handlers; handler failure semantics; in-process dispatch options (mediator notifications, hand-rolled dispatcher, Wolverine); translating to integration events + outbox (link data/arch); idempotency and ordering; testing events.
- **Decision guide:** pre- vs. post-commit; in-process vs. outbox.
- **Pitfalls:** handlers with side effects that cannot be rolled back; event payloads leaking entities; hidden control flow via events; lost events on crash.

### 3.9 `dotnet-pattern-specification-query-objects`
- **Scope:** encapsulating query criteria and read concerns.
- **Core topics:** specification pattern (composable predicates; expression-tree vs. in-memory), Ardalis.Specification and alternatives; query objects; reusable `IQueryable` extension methods; when specs help (reuse, domain-named rules) and when they obscure simple queries; read-model queries separate from aggregates; testing specs.
- **Decision guide:** specification vs. extension methods vs. direct LINQ in handlers.
- **Pitfalls:** specs hiding N+1/includes; over-generic spec frameworks; mixing domain rules and persistence concerns.

### 3.10 `dotnet-pattern-validation`
- **Scope:** where and how to validate.
- **Core topics:** layers of validation (input shape, request/business rules, domain invariants, database constraints) and who owns each; Data Annotations vs. FluentValidation vs. hand-written; minimal API validation support (verify current built-in options); validation pipeline integration (endpoint filters/behaviors); returning structured errors (`ValidationProblemDetails`); async validators and database checks (race conditions → rely on constraints); cross-field and conditional rules; localization of messages; reuse between client and server (Blazor); testing validators; FluentValidation licensing/versions (verify).
- **Decision guide:** attributes vs. fluent rules; validate in pipeline vs. in handler vs. domain.
- **Pitfalls:** duplicating rules across layers inconsistently; check-then-insert races; throwing for expected validation failures at API edge; validation that mutates.

### 3.11 `dotnet-pattern-mapping`
- **Scope:** object-to-object mapping decisions.
- **Core topics:** manual mapping (explicit, searchable, compile-time checked); projections in queries (`Select`) as the primary read mapping; convention mappers (AutoMapper — **verify current licensing/status**), source-generated mappers (Mapperly), others (Mapster); mapping boundaries (entity↔DTO, domain↔persistence, request→command); `ProjectTo` risks; flattening; testing mappings (configuration validation); performance; avoiding mapping altogether for trivial cases (records, shared contracts where acceptable).
- **Decision guide:** manual vs. generated vs. runtime convention mapper.
- **Contested:** AutoMapper (Bogard's own caveats) vs. manual; document criteria.
- **Pitfalls:** mapping logic with business rules; hidden queries during mapping (lazy loading); reflection-based mapping in AOT; silent unmapped members.

### 3.12 `dotnet-pattern-options-configuration`
- **Scope:** the Options pattern and strongly typed configuration (coordinate with web configuration skill; assign one owner in registry).
- **Core topics:** `IOptions<T>`, `IOptionsSnapshot<T>`, `IOptionsMonitor<T>` differences and lifetimes; validation (`ValidateDataAnnotations`, `ValidateOnStart`, custom validators); named options; configuration binding source generator; secrets and environment layering; avoiding `IConfiguration` leakage into business code; options for feature settings.
- **Pitfalls:** reading config at static init; mutable options; missing validation → runtime failures; secrets in source.

### 3.13 `dotnet-pattern-factory-builder-creation`
- **Scope:** controlled object creation.
- **Core topics:** static factory methods (named constructors) for invariants; factory delegates and DI; abstract factory rarely needed; builder pattern for complex objects and test data builders; object initializers/`required` as alternatives; fluent APIs (design guidance); options objects; `Lazy<T>`; object pooling pointers (link memory skill).
- **Pitfalls:** factory interfaces with one implementation and no purpose; builders for simple objects; fluent APIs that hide mandatory steps (use staged builders).

### 3.14 `dotnet-pattern-decorator-pipeline-middleware`
- **Scope:** cross-cutting behavior composition.
- **Core topics:** decorator via DI for logging/caching/retry/authorization; pipeline/behavior patterns (mediator behaviors, endpoint filters, ASP.NET Core middleware, `DelegatingHandler`); ordering semantics; chain of responsibility; interceptors (Castle DynamicProxy, DispatchProxy, source-generated) and their costs; AOP alternatives; testing decorators.
- **Decision guide:** decorator vs. middleware vs. behavior vs. attribute/filter.
- **Pitfalls:** order-dependent hidden behavior; decorators changing semantics; dynamic proxies breaking AOT; too many layers obscuring flow.

### 3.15 `dotnet-pattern-state-machines-workflow`
- **Scope:** explicit state/transition modeling.
- **Core topics:** state enum + guarded transitions in aggregates; State pattern with types; state machine libraries (Stateless, MassTransit/Wolverine saga state machines — verify status); persisting state; transitions as domain events; timeouts; visualization (DOT graphs); testing all transitions; workflow engines (Elsa, Temporal, Durable Functions) vs. in-code state machines — criteria for each.
- **Pitfalls:** scattered `if (status == ...)` checks; invalid transitions possible via setters; engine adoption for trivial flows.

### 3.16 `dotnet-pattern-anti-corruption-adapters`
- **Scope:** isolating external models and systems (strategic context in `dotnet-arch-ddd-strategic-integration`).
- **Core topics:** adapter/gateway pattern around third-party APIs and legacy systems; translation layers; typed clients; error and contract translation; anti-corruption layer placement; testing with fakes and recorded interactions (WireMock.Net, contract tests); avoiding leakage of external DTOs into domain.
- **Pitfalls:** external types in domain signatures; adapter containing business rules; wrapping with no translation.

### 3.17 `dotnet-pattern-unit-of-work-repository-concept` (pointer)
- Minimal skill: defines the patterns conceptually (Fowler PoEAA), notes that EF Core's `DbContext`/`DbSet` already implement them, and points to `dotnet-data-repository-uow-decision` for the decision. Do not duplicate content.

### 3.18 `dotnet-pattern-concurrency-idempotency`
- **Scope:** application-level patterns for safe repeated and concurrent operations (database mechanics in `dotnet-data-transactions-concurrency`).
- **Core topics:** idempotency keys for APIs and handlers; natural idempotency (upsert, set semantics); deduplication stores and unique constraints; optimistic concurrency at the application layer (ETags/versions); retries and safety; exactly-once myths; inbox pattern; compensating actions; locks and leases (distributed locks — pitfalls, fencing tokens).
- **Pitfalls:** idempotency stored after the side effect; keys without expiry policy; distributed locks as correctness mechanism; non-deterministic handlers.

### 3.19 `dotnet-pattern-feature-flags-strategy-config`
- **Scope:** runtime behavior switches.
- **Core topics:** `Microsoft.FeatureManagement`; flag types (release, ops, experiment, permission); flag lifecycle and cleanup; strategy selection by configuration; keyed services as strategies; testing both paths; avoiding flag-explosion and nested flags; dark launches and gradual rollout; tenant/user targeting.
- **Pitfalls:** stale flags; flags in domain logic; untested combinations; security decisions via flags.

### 3.20 `dotnet-pattern-anti-patterns-catalog`
- **Scope:** a recognition catalog (not a duplicate of the refactoring skill): service locator, anemic domain model, generic repository, god service/manager classes, singleton abuse, static helpers with state, primitive obsession, poltergeist classes, golden hammer, premature abstraction, "util" namespaces, leaky abstractions, circular dependencies, shared database integration, magic strings, boolean parameters, temporal coupling. Each entry: symptom, why it hurts, the fix, and a link to the owning skill.

---

## 4. Cross-Cutting Content Requirements for Every Pattern Skill

- **Problem/forces first**, then the pattern, then consequences.
- **Cost table:** indirection, testability, cognitive load, performance, reversibility.
- **When not to use** with a simpler alternative.
- **Modern C# form** vs. classic form where they differ.
- **Testing guidance** for code written with the pattern.
- **DI/lifetime notes** where the pattern involves services.
- **AOT/trimming note** where reflection or proxies are involved.
- **Library status:** license, maintenance, and alternatives, checked and dated.

---

## 5. Contested Topics in the Pattern Area (document all sides)

| Topic | Positions to represent | Deciding criteria |
|---|---|---|
| Interface per class | Test seam/DIP vs. needless indirection | Boundaries, multiple implementations |
| Rich domain model vs. transaction script | Encapsulation vs. simplicity | Domain complexity |
| Aggregates and persistence ignorance | Pure domain vs. EF-pragmatic domain | Tolerance for ORM constraints |
| Result/Option libraries vs. hand-rolled vs. exceptions | Functional style vs. idiomatic .NET | Team skill, consistency |
| Mapping libraries | Convention mappers vs. generators vs. manual | Scale, AOT, licensing |
| Specification pattern | Reuse vs. obscurity | Number of shared rules |
| Domain events pre- vs. post-commit | Atomicity vs. isolation of side effects | Need for outbox |
| Mediator pipeline behaviors vs. decorators | Convention vs. explicit DI | Existing stack |
| Strongly typed IDs everywhere | Safety vs. friction | Team size, serialization needs |
| Service locator/`IServiceProvider` | Always an anti-pattern vs. pragmatic uses | Framework constraints |
| Third-party DI container | Built-in sufficiency vs. features | Needed capabilities |
| DRY vs. duplication | Reuse vs. coupling | Change rate and ownership |
| FluentValidation vs. attributes vs. domain-only | Separation vs. simplicity | Rule complexity |
| Workflow engines vs. in-code state machines | Visibility vs. dependency | Process complexity |

---

## 6. Sources to Research (starting points)

- **Official:** Microsoft Learn (DI, Options, .NET architecture guides, Architecting Modern Web Applications, middleware docs), `dotnet/runtime` extensions repos.
- **Community (verify attribution before naming):**
  - Zoran Horvat — OO/functional design, value objects, refactoring, "illegal states unrepresentable".
  - Jimmy Bogard — domain modeling, DDD, MediatR/AutoMapper rationale, vertical slice.
  - Mark Seemann — DI, composition root, functional architecture.
  - Julie Lerman — DDD with EF Core.
  - Jeremy D. Miller — Lamar, Wolverine handler conventions, state machines/sagas.
  - Vladimir Khorikov — DDD pragmatism, value objects, functional-core.
  - Milan Jovanović, Steve "Ardalis" Smith, Andrew Lock, Derek Comartin, Scott Wlaschin, Nick Chapsas.
- **Books:** *Design Patterns* (GoF), *Patterns of Enterprise Application Architecture* (Fowler), *Domain-Driven Design* (Evans), *Implementing DDD* (Vernon), *Dependency Injection Principles, Practices, and Patterns* (Seemann/van Deursen), *Refactoring* (Fowler), *Functional Programming in C#* (Buonanno), *Unit Testing: Principles, Practices, and Patterns* (Khorikov).

---

## 7. Authoring Order for the Pattern Area

1. `solid-pragmatic` → `dependency-injection` → `options-configuration`
2. `gof-in-modern-dotnet` → `factory-builder-creation` → `decorator-pipeline-middleware`
3. `value-objects-strong-typing` → `ddd-tactical` → `rich-domain-model`
4. `validation` → `mapping` → `functional-csharp`
5. `domain-events` → `specification-query-objects` → `concurrency-idempotency`
6. `state-machines-workflow` → `anti-corruption-adapters` → `feature-flags-strategy-config`
7. `anti-patterns-catalog` → `unit-of-work-repository-concept` (pointer)

---

## 8. Bundle Mapping for Pattern Skills

(Names must resolve against the registry.)

| Bundle | Pattern skills included |
|---|---|
| web-api-starter | dependency-injection, options-configuration, validation, mapping |
| domain-modeling-ddd | ddd-tactical, rich-domain-model, value-objects-strong-typing, domain-events, specification-query-objects, functional-csharp (optional) |
| clean-or-slice-new-solution | solid-pragmatic, dependency-injection, decorator-pipeline-middleware |
| modular-monolith | domain-events, anti-corruption-adapters, dependency-injection |
| cqrs-and-messaging | concurrency-idempotency, decorator-pipeline-middleware, state-machines-workflow |
| code-review-pass | anti-patterns-catalog, solid-pragmatic |
| legacy-modernization | anti-corruption-adapters, dependency-injection, anti-patterns-catalog |
| beginner-path | solid-pragmatic, dependency-injection, gof-in-modern-dotnet (intro) |

---

## 9. Router Keywords (seed list)

`SOLID`, `single responsibility`, `interface segregation`, `dependency injection`, `DI`, `lifetime`, `scoped`, `singleton`, `captive dependency`, `service locator`, `composition root`, `keyed services`, `Scrutor`, `Autofac`, `Lamar`, `design pattern`, `strategy`, `decorator`, `factory`, `builder`, `observer`, `visitor`, `domain-driven design`, `DDD`, `aggregate`, `entity`, `value object`, `domain service`, `domain event`, `anemic`, `rich domain`, `invariant`, `illegal states`, `strongly typed id`, `primitive obsession`, `Result`, `Option`, `railway`, `LanguageExt`, `specification`, `FluentValidation`, `validation`, `AutoMapper`, `Mapperly`, `mapping`, `IOptions`, `options pattern`, `middleware`, `pipeline behavior`, `state machine`, `Stateless`, `anti-corruption layer`, `adapter`, `idempotency`, `feature flag`, `FeatureManagement`, `anti-pattern`.

---

## 10. Overlap Ownership Map (avoid duplicate content)

| Topic | Canonical owner | Pointer from |
|---|---|---|
| Repository/UoW decision | `dotnet-data-repository-uow-decision` | unit-of-work-repository-concept, ddd-tactical |
| CQRS/mediator | `dotnet-arch-cqrs-mediator` | decorator-pipeline-middleware, domain-events |
| Strategic DDD | `dotnet-arch-ddd-strategic-integration` | ddd-tactical, anti-corruption-adapters |
| Outbox/integration events | `dotnet-data-outbox-integration` / messaging | domain-events |
| Result vs. exceptions mechanics | `csharp-error-handling` | functional-csharp, rich-domain-model |
| Value object type mechanics | `csharp-types-immutability-value-semantics` | value-objects-strong-typing |
| Refactoring and smells | single owner chosen in registry | anti-patterns-catalog |
| Configuration providers/secrets | web configuration skill (or options skill — choose one) | options-configuration |
| Persistence of aggregates | `dotnet-data-efcore-ddd-persistence` | ddd-tactical, rich-domain-model |
| Idempotency at DB level | `dotnet-data-transactions-concurrency` | concurrency-idempotency |

---

## 11. Acceptance Checklist (Pattern Area)

- [ ] Each skill has frontmatter, scope, decision guide, pitfalls, examples, checklist, sources.
- [ ] Each pattern lists problem, cost, "when not to use", and a modern C# form.
- [ ] Contested topics in §5 each appear in at least one decision guide, with criteria rather than a verdict.
- [ ] Library claims (licensing, maintenance) verified and dated.
- [ ] Overlap ownership (§10) reflected in the registry; no duplicated guidance.
- [ ] Examples compile conceptually and use neutral domains.
- [ ] Expert attributions verified or omitted.
- [ ] Router keywords and registry metadata supplied for every skill.
