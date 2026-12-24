# .NET & C# Skills Collection — Web & Application Frameworks Sub-Blueprint

Expands §4.5 of `dotnet-skills-blueprint.md`. Input for an AI agent authoring the **web-area skills**. It defines the skill set, per-skill scope, key content points, contested topics, pitfalls, and sources. It does not contain the skills themselves. Follow the template, naming, and registry rules in the main blueprint and router document (area prefix: `web`).

Target: .NET 10 LTS / ASP.NET Core 10 (note .NET 8 differences). Verify every framework- and library-specific claim (APIs, licensing, status of Blazor render modes, built-in OpenAPI, identity features, third-party identity servers) against Microsoft Learn and the `dotnet/aspnetcore` repository before writing it.

---

## 1. Area Principles

1. **Secure by default.** Every skill states the security-relevant defaults and the mistakes that break them.
2. **Know the pipeline.** Explain where each feature sits in the request pipeline (middleware order, filters, endpoint filters) so guidance is principled.
3. **Minimal first, structure when earned.** Prefer the simplest hosting/endpoint model that fits; show when to add structure.
4. **Configuration, not code, for environment differences.** Options, secrets, and environment layering are first-class.
5. **Observable and operable.** Health, logging, tracing, and graceful shutdown are part of "done".
6. **Boundaries with other areas are respected.** HTTP contract design is owned by `dotnet-arch-api-design`; this area owns the framework mechanics.
7. **Represent experts fairly.** David Fowler, Damian Edwards, Andrew Lock, Milan Jovanović, Jimmy Bogard, Tim Corey and others differ on controllers vs. Minimal APIs, UI frameworks, and structure; capture criteria and verify attributions.

---

## 2. Skill Set Overview

| # | Skill name (proposed) | Depends on | Primary voices / sources to consult |
|---|---|---|---|
| 1 | `dotnet-web-hosting-and-startup` | — | Microsoft Learn, David Fowler, Damian Edwards, Andrew Lock |
| 2 | `dotnet-web-pipeline-middleware-routing` | 1 | Microsoft Learn, Andrew Lock, David Fowler |
| 3 | `dotnet-web-minimal-apis-vs-controllers` | 2 | Microsoft Learn, Damian Edwards, Milan Jovanović, Kevin Dockx |
| 4 | `dotnet-web-model-binding-validation-errors` | 3 | Microsoft Learn, Andrew Lock |
| 5 | `dotnet-web-authentication` | 2 | Microsoft Learn, Duende/OpenIddict/Keycloak docs, Andrew Lock, Dominick Baier/Brock Allen (verify) |
| 6 | `dotnet-web-authorization` | 5 | Microsoft Learn, Andrew Lock, Kevin Dockx |
| 7 | `dotnet-web-identity-and-user-management` | 5 | Microsoft Learn (ASP.NET Core Identity, passkeys — verify), Andrew Lock |
| 8 | `dotnet-web-configuration-and-secrets` | 1 | Microsoft Learn, Andrew Lock |
| 9 | `dotnet-web-logging-and-observability` | 1 | Microsoft Learn, OpenTelemetry docs, Serilog docs, Andrew Lock |
| 10 | `dotnet-web-health-checks-and-diagnostics` | 1 | Microsoft Learn, Andrew Lock |
| 11 | `dotnet-web-httpclient-and-outbound` | 8 | Microsoft Learn, Steve Gordon, Refit docs |
| 12 | `dotnet-web-security-hardening` | 5, 6 | OWASP, Microsoft Learn, Scott Helme (headers), Andrew Lock |
| 13 | `dotnet-web-blazor-components-and-render-modes` | 1 | Microsoft Learn, Daniel Roth, Steve Sanderson, Tim Corey, Egil Hansen |
| 14 | `dotnet-web-blazor-state-forms-auth` | 13 | Microsoft Learn, Tim Corey, Jon Hilton |
| 15 | `dotnet-web-razor-pages-and-mvc` | 2 | Microsoft Learn, Jon Hilton, Andrew Lock |
| 16 | `dotnet-web-realtime-signalr-sse` (links arch protocols skill) | 2 | Microsoft Learn, David Fowler |
| 17 | `dotnet-web-file-handling-and-streaming` | 3 | Microsoft Learn, Marc Gravell (Pipelines) |
| 18 | `dotnet-web-performance-and-scaling` | 2 | Microsoft Learn, Stephen Toub, David Fowler, Marc Gravell |
| 19 | `dotnet-web-rate-limiting-cors-compression` | 2 | Microsoft Learn, Andrew Lock |
| 20 | `dotnet-web-localization-and-globalization` | 1 | Microsoft Learn |
| 21 | `dotnet-web-minimal-templates-and-project-structure` | 1 | Tim Corey, Milan Jovanović, Microsoft Learn |
| 22 | `dotnet-web-worker-services-and-console-hosts` | 1 | Microsoft Learn, Stephen Cleary |
| 23 | `dotnet-web-desktop-mobile-overview` (optional) | — | Microsoft Learn (MAUI, WPF, WinUI), Tim Corey, Gerald Versluis |

Notes:
- API contract design (versioning, ProblemDetails shape, pagination, OpenAPI) is owned by `dotnet-arch-api-design`; skills 3 and 4 own the mechanics and link there.
- Observability design is owned by `dotnet-arch-observability`; skill 9 owns `ILogger`/Serilog/OpenTelemetry wiring in ASP.NET Core.
- Options pattern is owned by `dotnet-pattern-options-configuration` (or skill 8 — registry must choose one canonical owner).
- Skill 23 is optional; keep it a router-level overview unless desktop/mobile content is in scope.

---

## 3. Per-Skill Specifications

Each spec lists: **Scope**, **Core guidance topics**, **Decision guide**, **Pitfalls**, **Examples to include**, **Review checklist items**.

### 3.1 `dotnet-web-hosting-and-startup`
- **Scope:** `WebApplication` builder model, hosting, and lifecycle.
- **Core topics:** `WebApplication.CreateBuilder`, services vs. middleware phases; environments (`ASPNETCORE_ENVIRONMENT`) and environment-specific behavior; Kestrel (limits, HTTPS, HTTP/2/3, reverse proxy and forwarded headers); IIS/in-process hosting notes; graceful shutdown and `HostOptions.ShutdownTimeout`; `IHostApplicationLifetime`; `Program.cs` organization via extension methods; startup validation (`ValidateOnBuild`, options validation); making `Program` accessible for tests; minimal hosting vs. legacy `Startup` migration; AOT-compatible hosting (`CreateSlimBuilder`, `CreateEmptyBuilder` — verify).
- **Decision guide:** full vs. slim builder; reverse proxy (nginx/YARP/Azure) vs. Kestrel edge exposure.
- **Pitfalls:** missing forwarded headers behind proxies; heavy work in startup; secrets or environment logic hard-coded; long shutdown with in-flight requests dropped.
- **Examples:** `Program.cs` organized by feature extension methods; forwarded headers setup.

### 3.2 `dotnet-web-pipeline-middleware-routing`
- **Scope:** the request pipeline and endpoint routing.
- **Core topics:** middleware order (exception handling, HSTS/HTTPS redirection, static files, routing, CORS, authentication, authorization, rate limiting, response compression/caching, endpoints); writing custom middleware (convention-based vs. `IMiddleware`), short-circuiting; `UseExceptionHandler` and `IExceptionHandler`; endpoint routing (route templates, constraints, groups, metadata); filters (MVC filters vs. endpoint filters); request/response bodies (buffering and streaming pitfalls); `HttpContext` use rules (don't capture beyond request, thread-safety, `IHttpContextAccessor` caution); `Map`/`UseWhen` branching; static assets (`MapStaticAssets` — verify).
- **Decision guide:** middleware vs. filter vs. endpoint filter vs. handler logic.
- **Pitfalls:** wrong middleware order (auth before routing, CORS placement); reading request body twice; storing `HttpContext` in singletons; exceptions swallowed by custom middleware; blocking calls.
- **Examples:** an ordered pipeline with comments; a correlation-ID middleware.

### 3.3 `dotnet-web-minimal-apis-vs-controllers`
- **Scope:** choosing and structuring endpoint styles.
- **Core topics:** Minimal API features (route groups, `TypedResults`, parameter binding, endpoint filters, OpenAPI metadata, DI in handlers); organizing endpoints (extension methods per feature, endpoint classes, REPR pattern — compare); controllers (`[ApiController]` behaviors, filters, conventions, model binding, `ActionResult<T>`); mixing styles; testability; performance differences (small); source-generated minimal API pieces and AOT (verify); versioning hooks; consistency rules for a codebase.
- **Decision guide:** Minimal vs. controllers by team, feature needs (filters, conventions, large API surface), and AOT requirements.
- **Contested:** document Edwards/Fowler (framework direction), Jovanović (feature-based minimal APIs), controller-based traditions with criteria.
- **Pitfalls:** giant `Program.cs`; business logic inside endpoint lambdas; inconsistent result types; skipping `TypedResults` so OpenAPI is incomplete; fat controllers.
- **Examples:** a feature-grouped endpoint module; the same endpoint in both styles.

### 3.4 `dotnet-web-model-binding-validation-errors`
- **Scope:** binding input, validating it, and returning consistent errors.
- **Core topics:** binding sources (`[FromRoute]`, `[FromQuery]`, `[FromBody]`, `[AsParameters]`, `[FromForm]`/form binding in Minimal APIs — verify), custom binders, `IParsable<T>` binding; built-in validation support in Minimal APIs (verify current status) vs. FluentValidation endpoint filters (link `dotnet-pattern-validation`); `ProblemDetails`/`ValidationProblem` responses; `IExceptionHandler` and `AddProblemDetails`; avoiding over-posting (DTOs instead of entities); JSON options for requests (`System.Text.Json`); request size limits; antiforgery for forms.
- **Pitfalls:** binding directly to entities; accepting unbounded payloads; inconsistent error shapes between validation and exceptions; leaking exception details in production.
- **Examples:** unified error handling setup; filter-based validation.

### 3.5 `dotnet-web-authentication`
- **Scope:** authenticating callers (who are you).
- **Core topics:** schemes and handlers; cookie authentication (secure flags, SameSite, sliding expiration); JWT bearer (validation parameters, key rotation, audience/issuer, clock skew, avoiding long-lived tokens); OpenID Connect and OAuth 2.0 flows (authorization code + PKCE; avoid implicit/ROPC); BFF pattern for SPAs/Blazor (tokens kept server-side); external providers (Entra ID, Google, etc.); identity servers (Duende IdentityServer — **commercial licensing, verify**, OpenIddict, Keycloak, Entra External ID — compare); API keys and machine-to-machine (client credentials, managed identities); token refresh; multi-scheme setups and policy schemes; testing authentication.
- **Decision guide:** cookies vs. JWT; build vs. buy identity provider; BFF vs. SPA-held tokens.
- **Pitfalls:** disabling token validation; storing tokens in `localStorage`; symmetric secrets in source; not validating audience; long-lived access tokens; rolling your own crypto.
- **Examples:** JWT bearer configuration from options; OIDC login with cookie session.

### 3.6 `dotnet-web-authorization`
- **Scope:** what an authenticated caller may do.
- **Core topics:** roles vs. claims vs. policies; requirements and handlers; resource-based authorization (`IAuthorizationService`); fallback and default policies (secure by default: require authenticated unless `AllowAnonymous`); endpoint-level metadata (`RequireAuthorization`) and route-group policies; permission-based models; multi-tenant authorization; claims transformation (caution); authorization in Blazor; testing policies; returning 401 vs. 403 vs. 404 conventions; avoiding authorization logic scattered in handlers.
- **Decision guide:** roles vs. policy vs. resource-based; permission claims vs. database lookup.
- **Pitfalls:** missing authorization on new endpoints (insecure-by-default); trusting client-supplied IDs without ownership checks (IDOR); role explosion; authorization only in UI.
- **Examples:** fallback policy; ownership-check handler.

### 3.7 `dotnet-web-identity-and-user-management`
- **Scope:** ASP.NET Core Identity and user lifecycle.
- **Core topics:** Identity setup with EF Core; password hashing and policy (follow current guidance), lockout, MFA/TOTP, passkeys/WebAuthn support (verify availability by version), email confirmation, password reset; Identity API endpoints (`MapIdentityApi` — verify intended use and limitations); customizing user/role models; external logins; account enumeration prevention; data protection API and key storage (multi-instance); GDPR concerns (export/delete); when to externalize to an identity provider.
- **Pitfalls:** custom password hashing; leaking whether an account exists; unprotected keys across instances; using Identity API endpoints without understanding limitations.

### 3.8 `dotnet-web-configuration-and-secrets`
- **Scope:** configuration sources, layering, and secrets handling in ASP.NET Core (options pattern mechanics link to `dotnet-pattern-options-configuration`).
- **Core topics:** provider order and precedence (appsettings, environment variables, command line, user secrets, key vault); hierarchical keys (`__`); user secrets for development only; Azure Key Vault/AWS Secrets Manager/managed identity; configuration reload; connection strings; Kubernetes/Container Apps configuration; strongly typed binding with validation; never committing secrets; secret rotation.
- **Pitfalls:** secrets in `appsettings.json`; environment-specific logic scattered in code; unvalidated configuration discovered at runtime.

### 3.9 `dotnet-web-logging-and-observability`
- **Scope:** wiring logging, metrics, and tracing in ASP.NET Core.
- **Core topics:** `ILogger` providers and filtering by category/level; Serilog vs. built-in (criteria); structured logging and enrichment (correlation IDs, user/tenant); request logging (`UseHttpLogging`, Serilog request logging) and PII redaction; OpenTelemetry setup (traces, metrics, logs, OTLP exporters, ASP.NET Core/HttpClient/EF instrumentation); built-in metrics (`Meter`) and custom metrics; sampling; Application Insights/Azure Monitor, Grafana/Prometheus/Jaeger/Seq/Aspire dashboard options; log levels and volume cost; health vs. metrics.
- **Pitfalls:** logging request bodies with secrets; high-cardinality labels; logging at Information on hot paths; missing trace propagation; two logging pipelines duplicating output.
- **Note:** `ILogger` call-site rules live in `csharp-logging-and-diagnostics-in-code`; telemetry design in `dotnet-arch-observability`.

### 3.10 `dotnet-web-health-checks-and-diagnostics`
- **Scope:** liveness/readiness and runtime diagnostics endpoints.
- **Core topics:** `AddHealthChecks`, liveness vs. readiness vs. startup probes; dependency checks (database, cache, broker) and cost; timeouts; tags and separate endpoints; response writers; securing health endpoints; Kubernetes/Container Apps probe configuration; `dotnet-counters`/`dotnet-dump` access in containers; feature to expose build/version info; graceful degradation.
- **Pitfalls:** liveness checks that call dependencies (cascading restarts); exposing detail publicly; slow checks blocking probes.

### 3.11 `dotnet-web-httpclient-and-outbound`
- **Scope:** calling other HTTP services from ASP.NET Core (resilience policy design in `dotnet-arch-resilience`).
- **Core topics:** `IHttpClientFactory` (named/typed clients), handler lifetime and DNS refresh, `SocketsHttpHandler` pooling; `AddStandardResilienceHandler`; timeouts (client vs. per-request); `DelegatingHandler`s for auth/correlation; token acquisition and caching; Refit/Kiota/generated clients comparison; error mapping; streaming responses; testing with `HttpMessageHandler` fakes and WireMock; avoiding `new HttpClient()` per request and avoiding a static client without DNS refresh considerations.
- **Pitfalls:** socket exhaustion; no timeouts; swallowing non-success status codes; logging full outbound bodies; leaking auth tokens in logs.

### 3.12 `dotnet-web-security-hardening`
- **Scope:** web-app security controls (OWASP-aligned) in ASP.NET Core.
- **Core topics:** HTTPS/HSTS, security headers (CSP, X-Content-Type-Options, frame-ancestors, Referrer-Policy), CORS configuration done correctly, antiforgery/CSRF for cookie auth, XSS prevention (encoding, Blazor/Razor defaults, `MarkupString` risks), SQL injection (link data skills), SSRF, open redirects (`LocalRedirect`), file upload risks, deserialization risks, mass assignment, secrets and data protection, logging hygiene, dependency vulnerabilities, rate limiting and abuse protection, error handling without information leakage, secure cookies, clickjacking, security testing pointers (link `dotnet-test-security-testing`), OWASP Top 10 mapping table.
- **Pitfalls:** wildcard CORS with credentials; CSP disabled for convenience; trusting `X-Forwarded-*` blindly; verbose errors in production.

### 3.13 `dotnet-web-blazor-components-and-render-modes`
- **Scope:** Blazor application model and component design.
- **Core topics:** Blazor Web App render modes (static SSR, Interactive Server, WebAssembly, Auto — verify details for the target version), choosing per component/page; component lifecycle (`OnInitialized(Async)`, `OnParametersSet`, `OnAfterRender`), parameters/cascading values, `EventCallback`, `RenderFragment`, `@key`, `ShouldRender`; streaming rendering; enhanced navigation; JS interop; error boundaries; component libraries; performance (virtualization, avoiding unnecessary renders, circuit memory); disposing resources/event subscriptions; prerendering and state persistence (`PersistentComponentState`); static SSR forms; Blazor Hybrid mention.
- **Decision guide:** render mode by interactivity, latency, scale, offline needs; Blazor vs. Razor Pages/MVC vs. SPA frameworks.
- **Contested:** Blazor vs. JS frameworks; Server vs. WASM vs. Auto (criteria).
- **Pitfalls:** assuming server-only services exist on WASM; state lost between prerender and interactive; heavy work in `OnAfterRender`; scoped service semantics differing by render mode; memory leaks via event handlers; circuit scaling blind spots.

### 3.14 `dotnet-web-blazor-state-forms-auth`
- **Scope:** state, forms, and authentication in Blazor.
- **Core topics:** state management options (component state, cascading values, DI scoped services, browser storage, URL state, state containers, `PersistentComponentState`); forms and validation (`EditForm`, `DataAnnotations`, FluentValidation integration, enhanced forms, antiforgery); authentication/authorization (`AuthenticationStateProvider`, `AuthorizeView`, cascading auth state, auth across render modes, BFF-style token handling); calling APIs (typed `HttpClient` per render mode); error handling UX; testing with bUnit (link testing skill).
- **Pitfalls:** holding tokens in WASM storage; trusting client-side authorization; leaking server-side secrets into WASM bundles; scoped services shared across circuit incorrectly.

### 3.15 `dotnet-web-razor-pages-and-mvc`
- **Scope:** server-rendered UI with Razor Pages/MVC.
- **Core topics:** when Razor Pages (page-focused) vs. MVC (controllers/views) vs. Blazor fits; page models, handlers, tag helpers, view components, partials, layouts; model binding and validation in UI; antiforgery; HTMX integration as a progressive enhancement approach (verify as an option); Areas; localization; response caching; client assets (static asset handling, bundling alternatives); testing page models.
- **Decision guide:** Razor Pages vs. MVC vs. Blazor vs. SPA + API.
- **Pitfalls:** fat controllers/page models; business logic in views; unencoded output via `Html.Raw`.

### 3.16 `dotnet-web-realtime-signalr-sse`
- **Scope:** SignalR and server-push mechanics in ASP.NET Core (protocol choice lives in `dotnet-arch-grpc-graphql-realtime`).
- **Core topics:** hubs, groups, strongly typed hubs, client types; authentication for hubs (token via query for WebSockets caveats); scaling out (Redis backplane/Azure SignalR); connection lifetime and reconnection; streaming; Server-Sent Events (`TypedResults.ServerSentEvents` — verify); message size/limits; backpressure; background services pushing to hubs (`IHubContext`); testing hubs.
- **Pitfalls:** per-instance in-memory state; broadcasting sensitive data to wrong groups; sticky-session assumptions; unbounded message buffering.

### 3.17 `dotnet-web-file-handling-and-streaming`
- **Scope:** uploads, downloads, and large payloads.
- **Core topics:** `IFormFile` vs. streaming uploads, size limits, antivirus/validation, content-type sniffing and extension allow-lists, safe file names and storage paths, blob storage and pre-signed URLs, range requests and `Results.File`/`Stream`, large downloads and response streaming, `PipeReader`/`PipeWriter`, `IAsyncEnumerable` streaming responses, multipart handling, temp files cleanup.
- **Pitfalls:** buffering large uploads in memory; trusting client filename/content type; path traversal; storing uploads in web root; unbounded request size.

### 3.18 `dotnet-web-performance-and-scaling`
- **Scope:** making ASP.NET Core apps fast and scalable.
- **Core topics:** async all the way and thread-pool starvation; response compression; output caching and response caching (architecture caching skill owns strategy); HTTP/2/3; connection limits; Kestrel tuning; avoiding large object allocations; `System.Text.Json` source generation; pooling; minimizing middleware work; load balancing and statelessness (session state, data protection keys, distributed cache); scaling out vs. up; container resource limits and GC settings (server GC vs. workstation, memory limits); profiling workflow (`dotnet-counters`, `dotnet-trace`, Application Insights profiler); startup time (ReadyToRun, AOT, tiered compilation); benchmark with load tools (link testing skills).
- **Pitfalls:** sync-over-async blocking threads; in-memory session with multiple instances; logging at hot paths; caching authenticated responses incorrectly.

### 3.19 `dotnet-web-rate-limiting-cors-compression`
- **Scope:** edge-policy middleware.
- **Core topics:** built-in rate limiter (fixed/sliding window, token bucket, concurrency; per-IP/per-user/per-tenant partitioning; queueing; 429 responses and `Retry-After`; distributed limits and gateways); CORS (policies, preflight, credentials, origin allow-lists, per-endpoint policies); response compression (BREACH considerations with HTTPS and secrets); request decompression; request timeouts middleware; request size limits; forwarded IP correctness for limits.
- **Pitfalls:** limiting by spoofable headers; per-instance limits in multi-instance deployments assumed global; allow-any-origin with credentials; compression of sensitive reflected content.

### 3.20 `dotnet-web-localization-and-globalization`
- **Scope:** culture, resources, and localization in web apps.
- **Core topics:** request localization middleware, culture providers, `IStringLocalizer`/`IViewLocalizer`, resource files vs. alternatives, formatting dates/numbers per culture, time zones for users, RTL support, localized validation messages, URL-based culture routing, Blazor localization specifics, invariant globalization mode and ICU in containers, testing cultures.
- **Pitfalls:** server culture used for user-facing formatting; missing ICU in minimal containers; hard-coded strings; culture-sensitive parsing of API input (link `csharp-strings-text-globalization`).

### 3.21 `dotnet-web-minimal-templates-and-project-structure`
- **Scope:** starting a web project and organizing it for beginners to intermediate teams (architecture styles live in the arch area).
- **Core topics:** choosing a template (web API, minimal API, Blazor Web App, Razor Pages); what to delete/keep from templates; solution/project layout for small apps; `launchSettings.json` vs. real configuration; essential first additions (error handling, logging, health checks, auth stub, config validation, tests project); `.gitignore`, `.editorconfig`, `global.json`, central package management (link ops skill); growth path to modular/slice structure (link arch skills); beginner-friendly explanations (Tim Corey-style practical flow).
- **Pitfalls:** premature layering; leaving sample controllers/weather forecast; committing secrets in launch settings; no tests project from day one.

### 3.22 `dotnet-web-worker-services-and-console-hosts`
- **Scope:** non-HTTP hosts built on the generic host.
- **Core topics:** Worker Service template, `BackgroundService`, hosted service lifecycle, DI/config/logging in console apps, graceful shutdown, running as Windows Service/systemd, Kubernetes jobs/CronJobs, command-line tooling (System.CommandLine — verify status), exit codes and error handling, scheduling (link arch background processing).
- **Pitfalls:** unhandled exceptions stopping the host silently; no cancellation handling; mixing HTTP and workers without lifecycle clarity.

### 3.23 `dotnet-web-desktop-mobile-overview` (optional)
- **Scope:** orientation for .NET MAUI, WPF, WinUI, WinForms, and Uno: when each fits, MVVM basics (CommunityToolkit.Mvvm), platform constraints, packaging pointers, and migration notes. Keep it a decision/orientation skill; deeper skills only if the collection scope expands.

---

## 4. Cross-Cutting Content Requirements for Every Web Skill

- **Pipeline position:** where the feature sits and what order constraints exist.
- **Secure-by-default note:** the default behavior, how it is weakened by mistakes, how to verify.
- **Config example** from `appsettings`/options rather than hard-coded values.
- **Testing guidance:** how to test with `WebApplicationFactory` (link testing skills).
- **Observability hooks:** logs/metrics/traces relevant to the feature.
- **Multi-instance behavior:** statelessness, shared keys/state, distributed concerns.
- **Version notes:** .NET 8 vs. 10 differences flagged "verify".
- **AOT/trimming note** where relevant (Minimal APIs, JSON source generation, DI).
- **Library status:** license, maintenance, alternatives (identity servers, mappers, validation libs), dated.

---

## 5. Contested Topics in the Web Area (document all sides)

| Topic | Positions to represent | Deciding criteria |
|---|---|---|
| Minimal APIs vs. controllers | Lightweight/AOT vs. convention/filter ecosystem | Team, API size, features needed |
| Blazor vs. JS SPA vs. Razor Pages/HTMX | Single language vs. ecosystem vs. simplicity | Interactivity, team skills, hiring |
| Blazor render modes | Server vs. WASM vs. Auto vs. static SSR | Latency, scale, offline, security |
| Cookies vs. JWT for first-party apps | Simplicity/security vs. statelessness | Client type, BFF viability |
| Build vs. buy identity provider | ASP.NET Core Identity/OpenIddict vs. hosted/commercial | Compliance, cost, expertise |
| Serilog vs. built-in logging | Features vs. fewer dependencies | Sinks/enrichment needs |
| Roles vs. policies vs. permission claims | Simplicity vs. granularity | Domain complexity |
| Swagger UI vs. Scalar vs. built-in OpenAPI only | Tooling choices after Swashbuckle changes | Maintenance status (verify) |
| Generated vs. hand-written API clients | Consistency vs. control | Contract maturity |
| Health check depth | Shallow liveness vs. dependency readiness | Orchestrator behavior |
| Project structure from templates | Layers vs. feature folders | Growth expectations |
| Server GC / container limits | Throughput vs. memory | Workload, container sizing |
| Global exception middleware vs. `IExceptionHandler` vs. filters | Central handling vs. per-endpoint | Framework version, consistency |

---

## 6. Sources to Research (starting points)

- **Official:** Microsoft Learn ASP.NET Core docs (fundamentals, security, Blazor, performance, host and deploy), `dotnet/aspnetcore` repo and design discussions, ASP.NET Core roadmap and "What's new" pages, OWASP Cheat Sheet Series, OpenTelemetry .NET docs, Kestrel and YARP docs.
- **Community (verify attribution before naming):**
  - David Fowler and Damian Edwards — ASP.NET Core internals, Minimal APIs, DI/async guidance.
  - Andrew Lock — ASP.NET Core deep dives, *ASP.NET Core in Action*.
  - Milan Jovanović — API structure, authentication/authorization, rate limiting, minimal API patterns.
  - Kevin Dockx — API design and security courses.
  - Jimmy Bogard — vertical slice endpoints.
  - Tim Corey — practical beginner-to-professional web and Blazor material.
  - Steve Sanderson, Daniel Roth — Blazor; Egil Hansen — bUnit; Jon Hilton — Razor Pages/Blazor/HTMX.
  - Scott Hanselman — ecosystem context and tooling.
  - Jeremy D. Miller — Wolverine HTTP as an alternative endpoint model (verify).
  - Nick Chapsas, Steve Gordon (HttpClient/performance).
- **Books:** *ASP.NET Core in Action* (Lock), *Pro ASP.NET Core* (Freeman), *Blazor in Action* (Chris Sainty), *Web API Security* (resources by Dockx/others — verify), OWASP ASVS.

---

## 7. Authoring Order for the Web Area

1. `hosting-and-startup` → `pipeline-middleware-routing` → `minimal-apis-vs-controllers`
2. `model-binding-validation-errors` → `configuration-and-secrets` → `logging-and-observability`
3. `authentication` → `authorization` → `security-hardening`
4. `httpclient-and-outbound` → `health-checks-and-diagnostics` → `rate-limiting-cors-compression`
5. `minimal-templates-and-project-structure` → `performance-and-scaling`
6. `blazor-components-and-render-modes` → `blazor-state-forms-auth`
7. `razor-pages-and-mvc` → `realtime-signalr-sse` → `file-handling-and-streaming`
8. `identity-and-user-management` → `localization-and-globalization` → `worker-services-and-console-hosts` → `desktop-mobile-overview` (optional)

---

## 8. Bundle Mapping for Web Skills

(Names must resolve against the registry.)

| Bundle | Web skills included |
|---|---|
| web-api-starter | hosting-and-startup, pipeline-middleware-routing, minimal-apis-vs-controllers, model-binding-validation-errors, configuration-and-secrets, minimal-templates-and-project-structure |
| web-api-secure | authentication, authorization, security-hardening, rate-limiting-cors-compression, health-checks-and-diagnostics, logging-and-observability |
| cloud-native-deploy | health-checks-and-diagnostics, logging-and-observability, configuration-and-secrets, httpclient-and-outbound |
| blazor-app | blazor-components-and-render-modes, blazor-state-forms-auth, authentication, httpclient-and-outbound, localization-and-globalization (optional) |
| high-performance-dotnet | performance-and-scaling, file-handling-and-streaming |
| beginner-path | minimal-templates-and-project-structure, minimal-apis-vs-controllers (or razor-pages-and-mvc), blazor-components-and-render-modes |
| legacy-modernization | hosting-and-startup (Startup → minimal hosting), razor-pages-and-mvc, authentication |
| cqrs-and-messaging | worker-services-and-console-hosts |
| code-review-pass | security-hardening (checks), pipeline-middleware-routing (ordering checks) |

---

## 9. Router Keywords (seed list)

`ASP.NET Core`, `Program.cs`, `WebApplication`, `Kestrel`, `forwarded headers`, `middleware`, `pipeline order`, `routing`, `endpoint filter`, `Minimal API`, `controller`, `ApiController`, `TypedResults`, `route group`, `model binding`, `ProblemDetails`, `IExceptionHandler`, `validation`, `authentication`, `JWT`, `bearer`, `OIDC`, `OpenID Connect`, `OAuth`, `cookie`, `BFF`, `Duende`, `OpenIddict`, `Keycloak`, `Entra`, `authorization`, `policy`, `claims`, `roles`, `resource-based`, `Identity`, `passkey`, `MFA`, `configuration`, `appsettings`, `user secrets`, `Key Vault`, `Serilog`, `OpenTelemetry`, `health check`, `readiness`, `liveness`, `HttpClient`, `IHttpClientFactory`, `Refit`, `CORS`, `CSRF`, `antiforgery`, `CSP`, `security headers`, `OWASP`, `rate limiting`, `Blazor`, `render mode`, `Interactive Server`, `WebAssembly`, `EditForm`, `AuthorizeView`, `Razor Pages`, `MVC`, `tag helper`, `HTMX`, `SignalR`, `Server-Sent Events`, `file upload`, `IFormFile`, `streaming`, `response compression`, `localization`, `IStringLocalizer`, `Worker Service`, `BackgroundService`, `MAUI`, `WPF`.

---

## 10. Overlap Ownership Map (avoid duplicate content)

| Topic | Canonical owner | Pointer from |
|---|---|---|
| HTTP API contract design (versioning, pagination, ProblemDetails shape) | `dotnet-arch-api-design` | minimal-apis-vs-controllers, model-binding-validation-errors |
| Validation rules and libraries | `dotnet-pattern-validation` | model-binding-validation-errors, blazor-state-forms-auth |
| Options pattern mechanics | `dotnet-pattern-options-configuration` | configuration-and-secrets |
| Telemetry design and OpenTelemetry strategy | `dotnet-arch-observability` | logging-and-observability |
| `ILogger` call-site rules | `csharp-logging-and-diagnostics-in-code` | logging-and-observability |
| Resilience strategies | `dotnet-arch-resilience` | httpclient-and-outbound |
| Caching strategy | `dotnet-arch-caching` | performance-and-scaling |
| gRPC/GraphQL/protocol choice | `dotnet-arch-grpc-graphql-realtime` | realtime-signalr-sse |
| Background processing patterns | `dotnet-arch-background-processing` | worker-services-and-console-hosts |
| Security testing | `dotnet-test-security-testing` | security-hardening |
| Container/CI/CD details | ops skills | hosting-and-startup, health-checks |
| SQL injection and data access safety | data skills | security-hardening |
| Culture/string handling in code | `csharp-strings-text-globalization` | localization-and-globalization |
| Blazor testing | `dotnet-test-e2e-ui-blazor` | blazor skills |

---

## 11. Acceptance Checklist (Web Area)

- [ ] Each skill has frontmatter, scope, decision guide, pitfalls, examples, checklist, sources.
- [ ] Middleware ordering and secure-by-default behavior are explicit wherever relevant.
- [ ] Contested topics in §5 each appear in at least one decision guide, with criteria rather than a verdict.
- [ ] Authentication/authorization skills include token-handling and IDOR/ownership guidance.
- [ ] Framework and library claims (Blazor render modes, built-in OpenAPI, Identity APIs, passkeys, identity server licensing, FluentValidation/Swagger status) verified and dated.
- [ ] Multi-instance concerns (data protection keys, session, rate limits, SignalR) addressed.
- [ ] Overlap ownership (§10) reflected in the registry; no duplicated guidance.
- [ ] Examples contain no real secrets; placeholders are used.
- [ ] Router keywords and registry metadata supplied for every skill.
