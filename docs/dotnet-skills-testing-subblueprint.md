# .NET & C# Skills Collection — Testing & Quality Sub-Blueprint

Expands §4.6 of `dotnet-skills-blueprint.md`. Input for an AI agent authoring the **testing-area skills**. It defines the skill set, per-skill scope, key content points, contested topics, pitfalls, and sources. It does not contain the skills themselves. Follow the template, naming, and registry rules in the main blueprint and router document (area prefix: `test`).

Target: .NET 10 LTS / C# 14 (note .NET 8 differences). Verify every framework/library claim (xUnit v3, MSTest, NUnit, Microsoft.Testing.Platform, mocking libraries, licensing) against official docs and repositories before writing it.

---

## 1. Area Principles

1. **Tests are a design and safety tool, not a coverage number.** Skills teach what gives confidence per unit of cost.
2. **Test behavior, not implementation.** Prefer assertions on observable outcomes; minimize coupling to internals.
3. **Fast feedback pyramid, honest about trade-offs.** Cover pyramid, trophy, and honeycomb viewpoints with criteria.
4. **Real dependencies where cheap and faithful.** Prefer Testcontainers and in-process hosts over mocks for infrastructure; mock only at true boundaries.
5. **Deterministic and isolated.** Time, randomness, concurrency, and shared state are controlled (`TimeProvider`, seeded data, per-test resets).
6. **Tests are code.** Apply readability, naming, and maintainability standards.
7. **Represent experts fairly.** Jimmy Bogard, Jeremy D. Miller, Vladimir Khorikov, Mark Seemann, Milan Jovanović, and others differ on mocking and test scope (see §5); verify attributions.

---

## 2. Skill Set Overview

| # | Skill name (proposed) | Depends on | Primary voices / sources to consult |
|---|---|---|---|
| 1 | `dotnet-test-strategy` | — | Vladimir Khorikov, Jimmy Bogard, Kent C. Dodds (trophy), Martin Fowler (test pyramid), Mark Seemann |
| 2 | `dotnet-test-frameworks-xunit-nunit-mstest` | 1 | xUnit/NUnit/MSTest docs, Microsoft Learn, Microsoft.Testing.Platform docs |
| 3 | `dotnet-test-unit-design-and-structure` | 1, 2 | Vladimir Khorikov, Roy Osherove, Mark Seemann, Kent Beck |
| 4 | `dotnet-test-doubles-mocking` | 3 | Vladimir Khorikov, Mark Seemann, Martin Fowler ("Mocks Aren't Stubs"), NSubstitute/Moq/FakeItEasy docs |
| 5 | `dotnet-test-data-builders-fakers` | 3 | Bogus, AutoFixture, Mark Seemann, Nat Pryce |
| 6 | `dotnet-test-integration-webapplicationfactory` | 1, 2 | Microsoft Learn, Jimmy Bogard, Jeremy D. Miller (Alba), Milan Jovanović, Andrew Lock |
| 7 | `dotnet-test-containers-and-databases` | 6 | Testcontainers docs, Jimmy Bogard (Respawn), Milan Jovanović |
| 8 | `dotnet-test-async-concurrency-time` | 3 | Stephen Cleary, Microsoft Learn (`FakeTimeProvider`), Jon Skeet |
| 9 | `dotnet-test-snapshot-approval` | 3 | Simon Cropp (Verify), Approval Tests docs |
| 10 | `dotnet-test-architecture-tests` | — | NetArchTest, ArchUnitNET, Neal Ford, Milan Jovanović |
| 11 | `dotnet-test-property-based-and-fuzz` | 3 | FsCheck, Hypothesis-style concepts, Scott Wlaschin |
| 12 | `dotnet-test-contract-and-api-compat` | 6 | Pact.NET, OpenAPI diff tools, Microsoft Learn, Chris Richardson |
| 13 | `dotnet-test-mutation-and-coverage` | 3 | Stryker.NET docs, Coverlet/ReportGenerator docs, Vladimir Khorikov |
| 14 | `dotnet-test-e2e-ui-blazor` | 1 | Playwright for .NET, bUnit (Egil Hansen), Microsoft Learn |
| 15 | `dotnet-test-messaging-and-background-jobs` | 6 | Jeremy D. Miller (Wolverine testing), MassTransit test harness, Derek Comartin |
| 16 | `dotnet-test-legacy-characterization` | 3 | Michael Feathers, Zoran Horvat, Jimmy Bogard |
| 17 | `dotnet-test-performance-and-load` | 1 | BenchmarkDotNet docs, Adam Sitnik, k6/NBomber docs, Microsoft Learn |
| 18 | `dotnet-test-security-testing` | 6 | OWASP, Microsoft Learn, analyzers docs |
| 19 | `dotnet-test-quality-gates-ci` | 13 | Microsoft Learn, SonarSource docs, GitHub Actions/Azure DevOps docs |
| 20 | `dotnet-test-benchmarking-methodology` (owner of benchmarking; linked from language memory skill) | — | BenchmarkDotNet docs, Adam Sitnik, Stephen Toub |
| 21 | `dotnet-test-tdd-and-workflow` | 3 | Kent Beck, Jimmy Bogard, Tim Corey (approachable intro), Zoran Horvat |

Notes:
- Static analysis/Roslyn analyzers live in `csharp-code-style-naming-analyzers`; this area covers quality gates around them.
- Skill 7 shares scope with `dotnet-data-testing`; the registry must record one canonical owner (recommended: `dotnet-data-testing` owns data-access test mechanics; this skill owns container/test-infrastructure mechanics) and cross-link.
- Skill 20 owns benchmarking methodology; skill 17 covers load/system performance.

---

## 3. Per-Skill Specifications

Each spec lists: **Scope**, **Core guidance topics**, **Decision guide**, **Pitfalls**, **Examples to include**, **Review checklist items**.

### 3.1 `dotnet-test-strategy`
- **Scope:** deciding what to test, at which level, with which tools.
- **Core topics:** goals of testing (regression safety, design feedback, documentation); test pyramid vs. testing trophy vs. honeycomb; test size by speed/isolation/dependencies; what to test at each level (domain logic: unit; use cases/slices: integration; critical journeys: e2e); choosing seams; classical (Chicago/state-based) vs. mockist (London) schools; coverage as a signal not a target; cost/benefit and flakiness budgets; testing in vertical slice vs. layered architectures; risk-based testing; what *not* to test (framework code, trivial getters, third-party internals).
- **Decision guide:** per architecture style and per risk profile, the recommended test mix.
- **Pitfalls:** ice-cream-cone (mostly e2e); 100% coverage mandates; testing private methods; tests that mirror implementation.
- **Examples:** a test plan for a small API, with the mix justified.
- **Contested:** pyramid vs. trophy; classic vs. mockist — document criteria.

### 3.2 `dotnet-test-frameworks-xunit-nunit-mstest`
- **Scope:** framework features and selection.
- **Core topics:** xUnit v3 (`[Fact]`, `[Theory]`, `MemberData`/`ClassData`/`TheoryData<T>`, fixtures `IClassFixture`/`ICollectionFixture`, `IAsyncLifetime`, parallelism model, test output, `TestContext` — verify v3 specifics); NUnit and MSTest equivalents and differences (setup/teardown lifecycle, parameterization, parallelization); Microsoft.Testing.Platform vs. VSTest runner (verify status); `dotnet test` options and filters; test project structure/naming and `Directory.Build.props` for tests; assertion libraries (built-in, Shouldly, AwesomeAssertions, FluentAssertions — **verify licensing/maintenance status**); test categories/traits; running in IDE/CI; migrating between frameworks.
- **Decision guide:** which framework for a new project; assertion library choice.
- **Pitfalls:** shared mutable state across tests with parallelization; static fixtures; hard-to-find test output; heavy constructor work; async `void` tests.

### 3.3 `dotnet-test-unit-design-and-structure`
- **Scope:** writing good unit tests and designing code to be testable.
- **Core topics:** Arrange-Act-Assert; one behavior per test; naming conventions (behavior-focused, e.g., `Should_X_when_Y`) with tradeoffs; the unit of behavior vs. unit of code; testing pure domain logic; the functional core/imperative shell as testability design; avoiding logic in tests; parameterized tests for rule tables; asserting on outcomes/state vs. interactions; test readability (helper methods, builders); handling exceptions and `Result` in assertions; testing `ILogger` output rarely; testing `internal` via `InternalsVisibleTo`; refactoring-resistant tests; the four pillars of a good test (Khorikov: protection against regressions, resistance to refactoring, fast feedback, maintainability).
- **Decision guide:** unit vs. integration for a given piece of logic; when a test needs a seam and how to introduce one.
- **Pitfalls:** over-specified tests; multiple asserts on unrelated behavior; conditional logic in tests; test interdependence; testing implementation via reflection.
- **Examples:** a before/after of a brittle test turned into a behavior test.

### 3.4 `dotnet-test-doubles-mocking`
- **Scope:** test doubles (dummy, stub, fake, spy, mock) and mocking libraries.
- **Core topics:** vocabulary (Fowler/Meszaros); mocks for outgoing interactions vs. stubs for incoming data (Khorikov); fakes for in-memory implementations; mocking libraries (NSubstitute, Moq, FakeItEasy — **verify maintenance, trust, and licensing history**); mocking boundaries only (own code vs. third-party; avoid mocking types you don't own — wrap them); strict vs. loose; verifying interactions sparingly; mocking `HttpClient` via `HttpMessageHandler`, `TimeProvider`, `IFileSystem` abstractions; manual fakes vs. libraries; avoiding mock-heavy tests for EF (`DbContext` mocking pitfalls); auto-mocking containers.
- **Decision guide:** real object vs. fake vs. stub vs. mock; library vs. hand-written fake.
- **Contested:** mock libraries vs. handwritten fakes vs. real collaborators — Seemann, Khorikov, Bogard perspectives with criteria.
- **Pitfalls:** verifying every call; mocking value objects; mocking `IQueryable`/`DbSet`; setups copy-pasted across tests; tests passing with mocks but failing in production.

### 3.5 `dotnet-test-data-builders-fakers`
- **Scope:** creating test data without noise.
- **Core topics:** Object Mother vs. Test Data Builder pattern; Bogus (fakers, seeds for determinism), AutoFixture (customizations, `AutoData` attributes, pitfalls like hidden randomness); builders for domain aggregates respecting invariants; meaningful defaults with explicit overrides; shared vs. per-test data; deterministic seeds and logging seeds on failure; avoiding giant fixture files; data for integration tests (factory methods inserted via `DbContext`); handling unique constraints.
- **Pitfalls:** random data causing flaky tests without reproducibility; builders bypassing domain rules; fixtures coupling many tests.

### 3.6 `dotnet-test-integration-webapplicationfactory`
- **Scope:** in-process integration tests of ASP.NET Core apps.
- **Core topics:** `WebApplicationFactory<TEntryPoint>` (`public partial class Program`), custom factories, `ConfigureWebHost`/`ConfigureTestServices`; replacing services (external HTTP clients, time, message bus) vs. keeping real ones; test configuration and environment; authentication in tests (test auth handler, fake JWTs, claims injection); `HttpClient` usage and typed helpers; Alba as a higher-level alternative; testing minimal APIs and controllers; ProblemDetails/validation assertions; testing middleware and filters; startup performance (shared factory via fixtures); background services in tests; Aspire distributed testing (link arch Aspire); testing with real database (link skill 7); parallelism and isolation; logging output to test output.
- **Decision guide:** WebApplicationFactory vs. Alba vs. out-of-process end-to-end.
- **Pitfalls:** one factory per test (slow); leaking state between tests; mocking so much that nothing real is tested; relying on test order; hidden environment dependencies.
- **Examples:** a minimal factory with auth override; a vertical-slice integration test.

### 3.7 `dotnet-test-containers-and-databases`
- **Scope:** real infrastructure in tests via containers and resets.
- **Core topics:** Testcontainers for .NET (SQL Server, PostgreSQL, Redis, RabbitMQ, Azure emulators — verify currently supported modules); container lifecycle (per test run, per class, reuse), wait strategies, ports/connection strings; CI considerations (Docker availability, resource limits, image caching); schema creation (migrations vs. `EnsureCreated`) and cost; per-test reset strategies (Respawn, transaction rollback, snapshot/template databases, unique schema per test); parallel test isolation; seeding; why not the EF InMemory provider and the limits of SQLite; testing migrations and constraints; performance tuning (tmpfs, fsync off for Postgres in tests — verify); Aspire/Testcontainers interplay.
- **Decision guide:** reset strategy by speed vs. fidelity; one container per run vs. per class.
- **Pitfalls:** leaked containers; port collisions; tests depending on seed order; transaction-rollback tests hiding commit-time behavior; slow container starts per test.
- **Note:** coordinate with `dotnet-data-testing`; avoid duplication.

### 3.8 `dotnet-test-async-concurrency-time`
- **Scope:** deterministic tests for async, concurrent, and time-dependent code.
- **Core topics:** `async Task` tests (never `async void`); `FakeTimeProvider` and `TimeProvider` seams; testing timeouts/cancellation (`CancellationTokenSource` with controlled cancel); `TaskCompletionSource` to orchestrate interleavings; avoiding `Thread.Sleep`/`Task.Delay` in tests (polling helpers with timeouts as last resort); testing `Channel<T>` pipelines and background services; testing retries/resilience pipelines; concurrency tests (stress loops, `Barrier`, repeated runs), detecting races, thread-safety testing limits; flaky test diagnosis; random/GUID seams (`Guid` provider, `Random` with seed).
- **Pitfalls:** sleeps; asserting before async work completes; real clocks; swallowed exceptions in background tasks; order-dependent tests.

### 3.9 `dotnet-test-snapshot-approval`
- **Scope:** snapshot/approval testing with Verify.
- **Core topics:** when snapshots shine (serialized responses, generated code, emails, complex objects, EF queries/SQL, source generator output); Verify setup, scrubbers (dates, GUIDs), converters, `.verified` files and review workflow, diff tools; stable serialization; avoiding giant snapshots; snapshot of HTTP responses; Verify with Aspire/WebApplicationFactory; code review of snapshot changes; CI behavior for unreviewed received files.
- **Pitfalls:** rubber-stamping snapshot updates; non-deterministic data; huge brittle snapshots; sensitive data in snapshots.

### 3.10 `dotnet-test-architecture-tests`
- **Scope:** automated architecture rules (link `dotnet-arch-decisions-fitness-tests`; avoid duplicating — this skill owns the test mechanics).
- **Core topics:** NetArchTest and ArchUnitNET APIs; rules for layer dependencies, module isolation, naming, sealed/internal conventions, forbidden APIs (e.g., `DateTime.Now`), cyclic dependency detection; reading failures; baseline/“freezing” existing violations; speed and placement in CI; combining with analyzers (`BannedApiAnalyzers`); maintaining rules as architecture evolves.
- **Pitfalls:** rules so strict they block legitimate change; string-matching namespaces that rot; no failure messages explaining intent.

### 3.11 `dotnet-test-property-based-and-fuzz`
- **Scope:** generative testing.
- **Core topics:** properties (round-trip, idempotence, invariants, oracle/model-based, commutativity); FsCheck with xUnit (generators, shrinking, replay seeds); designing custom generators for domain types; stateful/model-based testing intro; where it pays off (parsers, serializers, money/date calculations, collections, state machines); fuzzing basics (SharpFuzz overview — verify), and combining with example-based tests.
- **Pitfalls:** weak properties that restate implementation; slow generators; unreproducible failures (log the seed).

### 3.12 `dotnet-test-contract-and-api-compat`
- **Scope:** keeping consumers and providers compatible.
- **Core topics:** consumer-driven contracts (Pact), provider verification; OpenAPI-based checks (spec diffing for breaking changes), schema validation of responses; message contract tests (schema registry, JSON schema); gRPC/proto compatibility (`buf breaking` style checks); public API analyzers for libraries (link `csharp-api-design-public-surface`); package validation; versioning tests; when contract tests beat end-to-end tests.
- **Pitfalls:** contracts that duplicate integration tests; no ownership for broker; ignoring backward compatibility in message schemas.

### 3.13 `dotnet-test-mutation-and-coverage`
- **Scope:** measuring test effectiveness.
- **Core topics:** line/branch coverage with Coverlet/`dotnet-coverage`, report generation, exclusions (`ExcludeFromCodeCoverage` discipline), meaningful thresholds (per-project, diff coverage); limitations of coverage; mutation testing with Stryker.NET (setup, mutators, thresholds, incremental mode, runtime cost, scoping to critical code); surviving mutants analysis; combining with code review; coverage in CI and PR comments.
- **Contested:** coverage thresholds as a gate vs. signals only.
- **Pitfalls:** gaming coverage with assertion-free tests; mutation testing across the whole solution on every commit; excluding inconvenient code.

### 3.14 `dotnet-test-e2e-ui-blazor`
- **Scope:** UI and end-to-end tests.
- **Core topics:** bUnit for Blazor components (rendering, events, services, JS interop mocking, render modes, async rendering); Playwright for .NET (locators, auto-waiting, tracing, auth state reuse, test isolation, parallelism, CI browsers/containers); page object/screen play patterns with restraint; testing against local app (WebApplicationFactory with real Kestrel, or Aspire); visual regression (screenshots) caution; accessibility checks (axe); minimal critical-journey set; flaky test handling.
- **Pitfalls:** brittle selectors; sleeps; giant e2e suites; shared accounts/data; testing everything through the UI.

### 3.15 `dotnet-test-messaging-and-background-jobs`
- **Scope:** testing asynchronous messaging and hosted services.
- **Core topics:** in-memory transports and test harnesses (MassTransit test harness, Wolverine tracked sessions, NServiceBus testing — verify APIs); asserting published/consumed messages; testing idempotency and retries; outbox tests; saga/state machine tests; `BackgroundService` testing (inject `TimeProvider`, channel inputs, stop tokens); integration with real brokers via Testcontainers; eventual consistency assertions with bounded polling; testing dead-letter handling.
- **Pitfalls:** arbitrary delays; asserting before processing completes; mocking the bus so nothing real runs.

### 3.16 `dotnet-test-legacy-characterization`
- **Scope:** adding tests to untested legacy code.
- **Core topics:** characterization (golden master) tests; seams (Feathers): extract and override, parameterize constructor, wrap static dependencies; approval tests for outputs; tests around database-heavy legacy code; incremental coverage on change areas; breaking dependencies safely with automated refactorings; scaffolding tests to delete later; legacy .NET Framework test setup.
- **Pitfalls:** refactoring before characterizing; cementing bugs without noting them; huge brittle golden masters.

### 3.17 `dotnet-test-performance-and-load`
- **Scope:** system-level performance and load testing (micro-benchmark methodology is owned by skill 20).
- **Core topics:** goals (latency percentiles, throughput, saturation); load tools (k6, NBomber, Azure Load Testing, Locust — compare); realistic scenarios and data; test environments; baselines and regression thresholds in CI; correlating with telemetry (link observability); soak, spike, stress tests; bottleneck analysis workflow; pitfalls of cloud noisy neighbors.
- **Pitfalls:** testing unrealistic data; ignoring warm-up; load generator bottlenecks; averaging instead of percentiles.

### 3.18 `dotnet-test-security-testing`
- **Scope:** testing security properties in .NET apps.
- **Core topics:** authorization tests (policy matrix for endpoints, forbidden/unauthorized cases, tenant isolation tests); input-validation and injection tests; dependency vulnerability scanning (`dotnet list package --vulnerable`, Dependabot) and SAST in CI; secret scanning; security headers/CORS tests; rate-limit tests; DAST basics (ZAP) overview; threat-model-driven test cases; testing multi-tenant data leakage.
- **Pitfalls:** only testing happy-path authorization; relying on UI to enforce permissions; scanner results ignored.

### 3.19 `dotnet-test-quality-gates-ci`
- **Scope:** wiring tests and quality checks into pipelines.
- **Core topics:** test stages (fast unit → integration → e2e), parallel/sharded runs; test result reporting (TRX, JUnit loggers), flaky test quarantine and tracking; coverage and mutation gates; analyzers/warnings-as-errors; SonarQube/SonarCloud; PR checks; caching NuGet and Docker layers; Testcontainers in CI (Docker-in-Docker, runners); test timeouts and hang dumps (`--blame-hang`); retry policies (caution); dashboards for test health.
- **Pitfalls:** retries masking flakiness; long-running monolithic test stages; gates that are routinely bypassed.

### 3.20 `dotnet-test-benchmarking-methodology`
- **Scope:** valid micro-benchmarks with BenchmarkDotNet.
- **Core topics:** when to benchmark; project setup (Release, separate project, `[Benchmark]`, `[MemoryDiagnoser]`, params, baselines); job configuration and runtimes (comparing .NET versions); avoiding dead-code elimination and constant folding; setup/cleanup; interpreting results (mean/median, error, allocations, outliers); disassembly/hardware counters (advanced); benchmarks in CI (noise caveats); documenting results; avoiding misleading benchmarks (cold start, I/O, GC effects); alternatives (`dotnet-counters`, profilers).
- **Pitfalls:** debug builds; benchmarking different work in variants; ignoring allocations; generalizing from micro to macro.

### 3.21 `dotnet-test-tdd-and-workflow`
- **Scope:** development workflow with tests.
- **Core topics:** TDD red-green-refactor, outside-in vs. inside-out, ATDD/BDD (Gherkin tools like Reqnroll — verify) with criteria for when BDD helps; test lists; fast feedback tools (`dotnet watch test`, IDE live testing, Continuous test runners); pairing tests with vertical-slice development; testing during refactoring; reviewing tests in code review; beginner-friendly introduction (Tim Corey-style practical flow).
- **Contested:** TDD always vs. test-after vs. test-with; BDD tooling value.
- **Pitfalls:** TDD dogma stalling delivery; BDD with no business participation; tests written only to satisfy coverage.

---

## 4. Cross-Cutting Content Requirements for Every Testing Skill

- **Fast/slow classification** and where the test runs in CI.
- **Determinism checklist:** time, randomness, concurrency, ordering, external services, shared state.
- **Isolation guidance:** parallelism, data resets, fixtures lifetime.
- **Readability:** naming and structure of the example tests.
- **Failure diagnostics:** assertion messages, logging, traces to debug failures.
- **Library status:** license, maintenance, and alternatives, verified and dated (particularly mocking and assertion libraries).
- **Version notes:** framework versions (xUnit v3, MTP) flagged "verify".
- **Security:** no real secrets or production data in tests; test credentials as placeholders.

---

## 5. Contested Topics in the Testing Area (document all sides)

| Topic | Positions to represent | Deciding criteria |
|---|---|---|
| Pyramid vs. trophy vs. honeycomb | Many unit tests vs. integration-heavy | Architecture, speed of integration tests |
| Classical vs. mockist TDD | State-based vs. interaction-based | Domain vs. coordination code |
| Mocking libraries vs. hand-written fakes | Convenience vs. maintainability | Boundary count, team preference |
| EF InMemory/SQLite vs. real database | Speed vs. fidelity | Confidence needed, CI capacity |
| Coverage targets | Threshold gates vs. signals | Team maturity |
| Mutation testing adoption | High-value vs. high-cost | Critical logic share |
| Test naming conventions | Method_State_Expected vs. behavior sentences | Readability, tooling |
| One assert per test | Strict vs. one behavior | Diagnostics vs. brevity |
| AutoFixture/random data | Productivity vs. reproducibility | Domain complexity |
| BDD/Gherkin | Shared language vs. overhead | Business involvement |
| Testing private/internal code | Via public API only vs. InternalsVisibleTo | Design clarity |
| Assertion libraries (licensing changes) | Fluent libraries vs. built-in asserts | License, features |
| TDD strictness | Test-first always vs. pragmatic | Problem type, team |
| E2E scope | Few critical journeys vs. broad UI suites | Maintenance cost |
| Test retries in CI | Reduce noise vs. mask flakiness | Flake tracking discipline |

---

## 6. Sources to Research (starting points)

- **Official:** Microsoft Learn (testing in .NET, integration tests in ASP.NET Core, `dotnet test`, Microsoft.Testing.Platform, code coverage), xUnit.net/NUnit/MSTest docs, Testcontainers for .NET docs, Playwright for .NET, bUnit docs, BenchmarkDotNet docs, Stryker.NET docs, Verify docs.
- **Community (verify attribution before naming):**
  - Vladimir Khorikov — *Unit Testing: Principles, Practices, and Patterns*, mocking guidance.
  - Jimmy Bogard — integration-focused testing, Respawn, vertical-slice testing.
  - Jeremy D. Miller — Alba, Wolverine testing, Storyteller, integration-first views.
  - Mark Seemann — test design, AutoFixture author, "Code That Fits in Your Head".
  - Milan Jovanović, Andrew Lock, Nick Chapsas, Stephen Cleary (async testing), Derek Comartin, Egil Hansen (bUnit), Simon Cropp (Verify), Adam Sitnik.
- **Books:** *Working Effectively with Legacy Code* (Feathers), *xUnit Test Patterns* (Meszaros), *Test-Driven Development by Example* (Beck), *Growing Object-Oriented Software, Guided by Tests* (Freeman/Pryce), *The Art of Unit Testing* (Osherove).

---

## 7. Authoring Order for the Testing Area

1. `strategy` → `frameworks-xunit-nunit-mstest` → `unit-design-and-structure`
2. `doubles-mocking` → `data-builders-fakers` → `async-concurrency-time`
3. `integration-webapplicationfactory` → `containers-and-databases`
4. `architecture-tests` → `snapshot-approval` → `quality-gates-ci`
5. `messaging-and-background-jobs` → `contract-and-api-compat`
6. `mutation-and-coverage` → `property-based-and-fuzz`
7. `e2e-ui-blazor` → `tdd-and-workflow`
8. `legacy-characterization` → `security-testing` → `performance-and-load` → `benchmarking-methodology`

---

## 8. Bundle Mapping for Testing Skills

(Names must resolve against the registry.)

| Bundle | Testing skills included |
|---|---|
| testing-foundation | strategy, frameworks-xunit-nunit-mstest, unit-design-and-structure, doubles-mocking, integration-webapplicationfactory, containers-and-databases, quality-gates-ci |
| web-api-starter | integration-webapplicationfactory, containers-and-databases |
| web-api-secure | security-testing |
| efcore-performance-tuning | benchmarking-methodology, performance-and-load |
| modular-monolith | architecture-tests, integration-webapplicationfactory |
| cqrs-and-messaging | messaging-and-background-jobs, contract-and-api-compat |
| async-and-concurrency | async-concurrency-time |
| high-performance-dotnet | benchmarking-methodology, performance-and-load |
| legacy-modernization | legacy-characterization, snapshot-approval |
| code-review-pass | unit-design-and-structure (test review), mutation-and-coverage (optional) |
| beginner-path | tdd-and-workflow, frameworks-xunit-nunit-mstest, unit-design-and-structure |
| blazor-app | e2e-ui-blazor |
| clean-or-slice-new-solution | architecture-tests |

---

## 9. Router Keywords (seed list)

`test`, `unit test`, `xUnit`, `NUnit`, `MSTest`, `Fact`, `Theory`, `fixture`, `Microsoft.Testing.Platform`, `dotnet test`, `assert`, `FluentAssertions`, `Shouldly`, `mock`, `Moq`, `NSubstitute`, `FakeItEasy`, `fake`, `stub`, `test double`, `AutoFixture`, `Bogus`, `test data builder`, `integration test`, `WebApplicationFactory`, `Alba`, `Testcontainers`, `Respawn`, `InMemory provider`, `test database`, `FakeTimeProvider`, `flaky test`, `Verify`, `snapshot`, `approval test`, `NetArchTest`, `ArchUnitNET`, `FsCheck`, `property-based`, `Pact`, `contract test`, `Stryker`, `mutation testing`, `Coverlet`, `code coverage`, `bUnit`, `Playwright`, `end-to-end`, `MassTransit test harness`, `characterization test`, `legacy code`, `load test`, `k6`, `NBomber`, `BenchmarkDotNet`, `benchmark`, `TDD`, `BDD`, `Reqnroll`, `test strategy`, `test pyramid`, `quality gate`.

---

## 10. Overlap Ownership Map (avoid duplicate content)

| Topic | Canonical owner | Pointer from |
|---|---|---|
| Data-access test mechanics | `dotnet-data-testing` | containers-and-databases |
| Container/Testcontainers infrastructure | `dotnet-test-containers-and-databases` | data-testing, integration tests |
| Architecture rules/ADRs | `dotnet-arch-decisions-fitness-tests` (concept) / `dotnet-test-architecture-tests` (mechanics) | each other |
| Benchmarking methodology | `dotnet-test-benchmarking-methodology` | `csharp-memory-performance` |
| Analyzers/style enforcement | `csharp-code-style-naming-analyzers` | quality-gates-ci |
| Async language semantics | `csharp-async-await` | async-concurrency-time |
| Time abstraction (`TimeProvider`) | `csharp-dates-and-time` | async-concurrency-time |
| Messaging semantics/outbox | arch/data messaging skills | messaging-and-background-jobs |
| Security practices | ops security skill | security-testing |
| Observability design | `dotnet-arch-observability` | performance-and-load |
| CI/CD pipelines | ops CI/CD skill | quality-gates-ci |
| Legacy refactoring | refactoring-and-code-smells owner | legacy-characterization |

---

## 11. Acceptance Checklist (Testing Area)

- [ ] Each skill has frontmatter, scope, decision guide, pitfalls, examples, checklist, sources.
- [ ] Examples show good and bad tests and follow AAA with clear naming.
- [ ] Determinism and isolation guidance present wherever time, concurrency, or shared state is involved.
- [ ] Contested topics in §5 each appear in at least one decision guide, with criteria rather than a verdict.
- [ ] Library/framework claims (xUnit v3, MTP, mocking/assertion library licensing and maintenance) verified and dated.
- [ ] CI considerations (Docker, parallelism, flakiness) covered in integration/e2e skills.
- [ ] Overlap ownership (§10) reflected in the registry; no duplicated guidance.
- [ ] No real secrets or production data in examples.
- [ ] Router keywords and registry metadata supplied for every skill.
