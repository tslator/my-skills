# .NET & C# Skills Collection — Index/Router Skill and Bundles Specification

Companion to `dotnet-skills-blueprint.md`. This document tells an AI agent how to author (1) the **index/router skill** that selects the right skills for a request, and (2) the **bundles** that group skills for common scenarios. It does not contain the topic skills themselves.

---

## 1. Purpose

With ~90 narrow skills, an agent needs a cheap, reliable way to decide which to load. The router skill:
- Is the **only skill that knows about the whole collection**.
- Loads **no domain guidance** itself; it only points to other skills.
- Keeps context small: the agent loads the router, then 1–5 topic skills.

---

## 2. Naming Convention (prerequisite)

The router and bundles depend on stable skill names. The authoring agent must follow:

- Pattern: `dotnet-<area>-<topic>` or `csharp-<topic>` (kebab-case, unique, never renamed without a deprecation note).
- Area prefixes: `lang`, `pattern`, `arch`, `data`, `web`, `test`, `ops`, `practice`.
- Examples: `csharp-async-await`, `dotnet-data-efcore-performance`, `dotnet-arch-vertical-slice`, `dotnet-test-integration`.
- Maintain a single **registry** (`registry.md` or `registry.json`) listing every skill: `name`, `area`, `one-line purpose`, `keywords`, `depends-on`, `see-also`, `status`, `target-version`. The router and bundles are generated/validated from this registry.

---

## 3. The Router Skill

### 3.1 Identity
- Folder: `dotnet-router/`
- `name: dotnet-router`
- `description` (must include triggers): *"Entry point for .NET and C# work. Use at the start of any task involving C#, .NET, ASP.NET Core, EF Core, Blazor, NuGet, or dotnet tooling to choose which specialized .NET skills to load. Does not itself contain implementation guidance."*

### 3.2 Required sections in `SKILL.md`

1. **How to use this skill** — 5 steps max (see §3.3).
2. **Intent → skill map** — table: task intent / keywords → primary skill → secondary skills.
3. **Area index** — per area, a list of `skill-name — one-line purpose`.
4. **Bundles** — pointer to bundle files (§4) with trigger phrases.
5. **Conflict & precedence rules** (§3.4).
6. **Escalation rules** — when no skill matches.
7. **Version note** — target .NET/C# versions and last-verified date.

Keep the body under ~250 lines; put the full table in `references/intent-map.md` and the area index in `references/skill-index.md`, linked from the body.

### 3.3 Routing procedure (the algorithm the router teaches)

1. **Classify the task** into one or more: *write code*, *review code*, *design/decide*, *debug/diagnose*, *migrate/upgrade*, *test*, *deploy/operate*, *learn/explain*.
2. **Identify the area(s)** from technologies and keywords in the request or visible in the repo (e.g., `DbContext` → data; `[ApiController]`/`MapGet` → web; `async`/`Task` → lang).
3. **Pick one primary skill** (best match to the main problem) and **up to 3 secondary skills** (cross-cutting concerns). Never load more than ~5 without a reason.
4. **Check for a matching bundle** (§4); if one fits, load its listed skills in its stated order instead of choosing ad hoc.
5. **Apply precedence** (§3.4), then proceed; mention which skills were used only if the user asks.

### 3.4 Conflict and precedence rules
- **Project conventions win**: if the repo has an `.editorconfig`, ADRs, or an established architecture, follow them over a skill's default; use the skill to inform, not override.
- **Specific over general**: a narrow skill (e.g., `dotnet-data-efcore-performance`) outranks a broad one (`dotnet-arch-style-selection`).
- **Safety first**: security and data-loss skills outrank style or convenience guidance.
- **Contested topics** (repository over EF Core, mediator libraries, Clean vs. Vertical Slice, Result vs. exceptions, etc.): do not silently pick a side; load the relevant skill's decision guide and ask or state the assumption.
- **Version constraint**: if the project targets .NET Framework or an older .NET, prefer the skill's version-differences section and avoid newer APIs.

### 3.5 Escalation rules
- No match → say so, use official Microsoft documentation, and suggest a new skill for the registry.
- Multiple equally good matches → ask one clarifying question about goal or constraint.
- Task outside .NET (e.g., pure front-end JS) → router should not claim it.

### 3.6 Intent → skill map: required coverage
The agent must supply at least one row for each of the following intents (extend freely):

| Intent / trigger phrases | Primary area | Typical skills (names are illustrative) |
|---|---|---|
| "async", "deadlock", "Task", "cancellation", "background" | lang | `csharp-async-await`, `dotnet-arch-background-processing` |
| "slow query", "N+1", "EF performance" | data | `dotnet-data-efcore-performance`, `dotnet-data-indexing` |
| "model entity", "value object", "aggregate" | pattern | `dotnet-pattern-ddd-tactical`, `dotnet-pattern-rich-domain-model`, `dotnet-data-efcore-modeling` |
| "migration", "schema change" | data | `dotnet-data-migrations` |
| "new Web API", "endpoint", "versioning", "ProblemDetails" | web | `dotnet-web-api-design`, `dotnet-web-pipeline` |
| "login", "JWT", "OIDC", "policy" | web | `dotnet-web-authn-authz`, `dotnet-ops-security` |
| "which architecture", "modular monolith", "microservices" | arch | `dotnet-arch-style-selection`, `dotnet-arch-modular-monolith` |
| "CQRS", "MediatR", "handler", "pipeline behavior" | pattern | `dotnet-pattern-cqrs-mediator`, `dotnet-arch-vertical-slice` |
| "outbox", "message bus", "idempotency", "saga" | arch | `dotnet-arch-messaging`, `dotnet-data-transactions` |
| "event sourcing", "Marten", "projection" | arch | `dotnet-arch-event-sourcing` |
| "unit test", "mock", "xUnit" | test | `dotnet-test-unit`, `dotnet-test-strategy` |
| "integration test", "Testcontainers", "WebApplicationFactory" | test | `dotnet-test-integration`, `dotnet-data-testing` |
| "result type", "error handling", "exceptions" | lang | `csharp-error-handling`, `csharp-functional-style` |
| "DI", "lifetime", "service registration" | pattern | `dotnet-pattern-dependency-injection`, `dotnet-web-configuration` |
| "memory", "allocation", "Span", "benchmark" | lang | `csharp-memory-performance`, `dotnet-test-benchmarking` |
| "logging", "tracing", "OpenTelemetry" | web | `dotnet-web-observability` |
| "Docker", "CI", "pipeline", "deploy" | ops | `dotnet-ops-containers`, `dotnet-ops-cicd` |
| "upgrade", "migrate from .NET Framework" | ops | `dotnet-ops-upgrade-migration` |
| "Blazor", "component", "render mode" | web | `dotnet-web-blazor` |
| "code review", "clean up", "refactor" | practice | `dotnet-practice-code-review`, `csharp-refactoring-smells` |
| "which library", "NuGet", "license" | practice | `dotnet-practice-choosing-libraries` |
| "learning", "beginner", "where to start" | practice | `dotnet-practice-learning-paths` |

---

## 4. Bundles

### 4.1 Definition
A **bundle** is an ordered list of existing skills for a recurring scenario. It contains **no guidance of its own** beyond a short workflow narrative.

### 4.2 Bundle file format
One file per bundle in `bundles/<bundle-name>.md`:

```markdown
---
name: bundle-<name>
description: <scenario and trigger phrases>
---
# <Bundle title>

## Scenario
## Load order
1. `skill-name` — why, what to take from it
2. ...
## Optional add-ons
- `skill-name` — when to add
## Workflow
Short numbered steps showing how the skills combine
## Decision points
Where the user/agent must choose (link to the skill's decision guide)
## Done when
Checklist drawn from the skills' review checklists
```

Rules:
- Max **7 core skills** per bundle; others go under optional add-ons.
- Reference skills **only by registry name**; validate that each exists.
- No duplicated content; a bundle may not restate skill rules.
- State the target .NET version assumption.

### 4.3 Required bundles (minimum set)

| Bundle | Scenario | Core skills (by topic; map to registry names) |
|---|---|---|
| **web-api-starter** | New REST API with database | API design, ASP.NET Core pipeline, configuration & options, EF Core fundamentals, validation, error handling/ProblemDetails, integration testing |
| **web-api-secure** | Hardening an API | Authn/authz, security practices, rate limiting/CORS, secrets/configuration, observability, health checks |
| **efcore-performance-tuning** | Slow data access | EF Core performance, SQL indexing/query plans, projections/bulk ops, concurrency & transactions, caching, benchmarking |
| **domain-modeling-ddd** | Complex business logic | DDD strategic, DDD tactical, rich domain model, immutability/value objects, EF Core modeling, domain events |
| **clean-or-slice-new-solution** | Choosing and scaffolding architecture | Architecture style selection, Clean Architecture, Vertical Slice, modular monolith, solution structure/central packages, architecture tests, ADRs |
| **modular-monolith** | Building with module boundaries | Modular monolith, vertical slice, messaging/outbox, EF Core multi-schema/multi-context, architecture tests, DI |
| **cqrs-and-messaging** | Commands/queries and async integration | CQRS/mediator, messaging patterns, outbox/idempotency, resilience, background processing, event sourcing (optional) |
| **async-and-concurrency** | Concurrency bugs or design | Async/await, cancellation, channels/background services, thread-safety, diagnostics |
| **testing-foundation** | Setting up tests | Testing strategy, unit testing, integration testing, data access in tests, architecture/snapshot tests, code analysis gates |
| **high-performance-dotnet** | Throughput/latency/memory work | Memory & performance, collections, strings, LINQ, benchmarking, diagnostics tooling, caching |
| **cloud-native-deploy** | Containerize & ship | Containers, CI/CD, Aspire, health checks, observability, resilience, configuration |
| **legacy-modernization** | .NET Framework → modern .NET | Upgrade & migration, nullable adoption, modern C# features, DI adoption, testing foundation, CI/CD |
| **code-review-pass** | Reviewing a PR | Code review, error handling, async, naming/style, security checks, EF performance checks |
| **beginner-path** | Learning .NET | Learning paths, modern C#, project structure, unit testing basics, EF Core basics, Blazor or ASP.NET basics |
| **blazor-app** | UI-centric app | Blazor, authn/authz, HTTP clients, validation, configuration, testing |

The authoring agent may add bundles but must not remove these without explanation.

### 4.4 Bundle validation
For each bundle verify: all skill names resolve in the registry; no circular "depends-on"; core count ≤ 7; order is sensible (foundation → specific → verification).

---

## 5. Dependency & Cross-Reference Rules for Topic Skills

So that the router and bundles stay accurate, every topic skill must include in its frontmatter or a metadata block:
- `area`
- `keywords` (router-matching terms, 5–15)
- `depends-on` (skills that must be understood first; keep to ≤2)
- `see-also` (adjacent skills; ≤5)
- `bundles` (bundles it appears in; generated)
- `target-version` and `last-verified`

Rules:
- Dependencies are acyclic.
- "see also" is informational; never auto-load.
- If a skill's scope changes, update the registry, router map, and affected bundles in the same change.

---

## 6. Generation Workflow for the Agent

1. Author topic skills per the blueprint; build `registry` as you go.
2. Generate `references/skill-index.md` from the registry (grouped by area).
3. Write the intent map (§3.6), expanding keywords from each skill's metadata.
4. Write the bundles (§4.3), validating names against the registry.
5. Write `dotnet-router/SKILL.md` last, so it reflects the final names.
6. Run validations (§7) and fix gaps.

---

## 7. Validation Checklist

**Router**
- [ ] Description contains triggers for C#, .NET, ASP.NET Core, EF Core, Blazor, tooling.
- [ ] Every registry skill appears in the area index exactly once.
- [ ] Every skill is reachable from at least one intent row or bundle.
- [ ] No domain guidance duplicated in the router.
- [ ] Precedence and escalation rules present.
- [ ] Body ≤ ~250 lines; detail in `references/`.

**Bundles**
- [ ] All required bundles from §4.3 exist.
- [ ] Skill names resolve; ≤ 7 core skills; acyclic.
- [ ] Each has scenario, load order, workflow, decision points, done-when.

**Routing quality (spot tests)** — for at least 20 sample prompts, confirm the router selects the expected primary skill, for example:
- "My EF query is slow when loading orders with lines" → `efcore-performance-tuning`
- "Should I use MediatR?" → CQRS/mediator skill, decision guide (contested)
- "Convert this WinForms app from .NET Framework 4.8" → `legacy-modernization`
- "Why does my controller deadlock on `.Result`?" → async-and-concurrency

---

## 8. Maintenance

- Update the registry first; regenerate index, intent map, and bundles from it.
- When a skill is renamed or deprecated, keep a redirect entry in the router (`old-name → new-name`) for at least one release cycle.
- Re-run the 20-prompt routing test after each collection change.
- Review bundles each November with the new .NET release.

---

## 9. Out of Scope

- Authoring topic-skill content (see the blueprint).
- Defining a single mandated architecture or stack.
- Tooling that auto-loads skills; this document defines content only.
