# .NET & C# Skills Collection — Tooling, DevOps & Operations Sub-Blueprint

Expands §4.7 of `dotnet-skills-blueprint.md`. Input for an AI agent authoring the **operations-area skills**. It defines the skill set, per-skill scope, key content points, contested topics, pitfalls, and sources. It does not contain the skills themselves. Follow the template, naming, and registry rules in the main blueprint and router document (area prefix: `ops`).

Target: .NET 10 LTS / SDK 10 (note .NET 8 differences). Verify every tool-, image-, and platform-specific claim (CLI flags, base image tags, GitHub Actions/Azure DevOps syntax, NuGet features, Aspire publishers, AOT support) against official docs before writing it. Pipeline YAML, Dockerfiles, and commands in skills must be checked for the current syntax and must never contain real secrets.

---

## 1. Area Principles

1. **Reproducible builds.** Same inputs, same outputs: pinned SDKs, locked/central package versions, deterministic builds.
2. **Automate the boring and the risky.** Build, test, scan, package, deploy, and migrate through pipelines, not by hand.
3. **Shift security left, but also run it.** Dependency, secret, and container scanning are standard stages, not extras.
4. **Small, fast, observable.** Fast pipelines, small images, and deployments that can be verified and rolled back.
5. **Platform-neutral first, platform-specific second.** Core guidance applies to any CI/host; GitHub Actions, Azure DevOps, Azure, AWS, and Kubernetes specifics are clearly separated.
6. **Safe by default for data and production.** Destructive operations (migrations, deletes) require explicit review steps (link data skills).
7. **Represent experts fairly.** Scott Hanselman, Andrew Lock, Nick Chapsas, Khalid Abuhakmeh, Tim Corey and the .NET/Azure teams stress different tools; capture criteria and verify attributions.

---

## 2. Skill Set Overview

| # | Skill name (proposed) | Depends on | Primary voices / sources to consult |
|---|---|---|---|
| 1 | `dotnet-ops-sdk-cli-and-build` | — | Microsoft Learn, Andrew Lock, Khalid Abuhakmeh |
| 2 | `dotnet-ops-solution-structure-central-packages` | 1 | Microsoft Learn, Andrew Lock, Milan Jovanović |
| 3 | `dotnet-ops-nuget-packaging-and-versioning` | 2 | Microsoft Learn, NuGet docs, Andrew Lock, Khalid Abuhakmeh |
| 4 | `dotnet-ops-dependency-management-supply-chain` | 2 | NuGet docs, GitHub docs, OWASP, Microsoft Learn |
| 5 | `dotnet-ops-ci-github-actions` | 1, 2 | GitHub Docs, Microsoft Learn, Andrew Lock, Nick Chapsas |
| 6 | `dotnet-ops-ci-azure-devops` | 1, 2 | Azure DevOps docs, Microsoft Learn |
| 7 | `dotnet-ops-containers-docker` | 1 | Microsoft Learn (containerize .NET), Docker docs, Andrew Lock, Richard Lander |
| 8 | `dotnet-ops-kubernetes-basics` | 7 | Kubernetes docs, Microsoft Learn, Aspire docs |
| 9 | `dotnet-ops-azure-hosting-options` | 7 | Microsoft Learn (App Service, Container Apps, AKS, Functions) |
| 10 | `dotnet-ops-aws-gcp-hosting-notes` (optional) | 7 | AWS/GCP .NET docs |
| 11 | `dotnet-ops-infrastructure-as-code` | 9 | Bicep/Terraform/Pulumi docs, Microsoft Learn, Aspire publishers (verify) |
| 12 | `dotnet-ops-release-deployment-strategies` | 5 | Microsoft Learn, Jez Humble/Dave Farley, Martin Fowler |
| 13 | `dotnet-ops-database-deployment-pipelines` | 5 | Microsoft Learn (EF migration bundles), Khalid Abuhakmeh, Flyway/DbUp docs |
| 14 | `dotnet-ops-native-aot-trimming-publish` | 1 | Microsoft Learn (Native AOT, trimming), David Fowler, Richard Lander |
| 15 | `dotnet-ops-security-practices` | 4 | OWASP, Microsoft Learn, NuGet audit docs, GitHub Advanced Security docs |
| 16 | `dotnet-ops-secrets-and-identity-in-cloud` | 9, 15 | Microsoft Learn (managed identity, Key Vault), Azure docs |
| 17 | `dotnet-ops-upgrade-migration` | 1 | Microsoft Learn (upgrade assistant, breaking changes), Scott Hanselman, Andrew Lock |
| 18 | `dotnet-ops-debugging-and-diagnostics` | 1 | Microsoft Learn (diagnostics tools), Sasha Goldshtein, Kevin Gosse, Stephen Cleary |
| 19 | `dotnet-ops-monitoring-and-incident-response` | 18 | Google SRE book, OpenTelemetry docs, Microsoft Learn |
| 20 | `dotnet-ops-developer-environment-and-productivity` | — | Scott Hanselman, JetBrains/Microsoft docs, Nick Chapsas |
| 21 | `dotnet-ops-source-control-and-branching` | — | Atlassian/GitHub docs, Trunk-Based Development site, Jez Humble |
| 22 | `dotnet-ops-aspire-deployment-pointer` (pointer to arch Aspire skill) | — | See architecture sub-blueprint |

Notes:
- Aspire application model is owned by `dotnet-arch-aspire-cloud-native`; skill 22 is a pointer, and Aspire deployment publishers are covered only to the extent verified.
- Observability design is owned by `dotnet-arch-observability`; skill 19 covers operating it (alerts, runbooks, incidents).
- Analyzer/style enforcement is owned by `csharp-code-style-naming-analyzers`; CI quality gates are in `dotnet-test-quality-gates-ci`.

---

## 3. Per-Skill Specifications

Each spec lists: **Scope**, **Core guidance topics**, **Decision guide**, **Pitfalls**, **Examples to include**, **Review checklist items**.

### 3.1 `dotnet-ops-sdk-cli-and-build`
- **Scope:** using the .NET SDK and CLI effectively and reproducibly.
- **Core topics:** `dotnet new/build/test/run/publish/pack/watch/format/tool`; `global.json` (SDK pinning, `rollForward`); target frameworks and multi-targeting; configurations (Debug/Release) and `Directory.Build.props/.targets`; MSBuild basics (properties, items, targets, conditions, `dotnet msbuild -pp` for debugging); restore behavior and lock files; deterministic builds and `ContinuousIntegrationBuild`; SourceLink and symbols; build warnings strategy (`TreatWarningsAsErrors`, `WarningsNotAsErrors`); `.slnx` solution format (verify status); file-based apps (`dotnet run file.cs` — verify availability); local tools via `dotnet-tools.json`; workloads; incremental builds and build performance (binlog analysis with MSBuild Structured Log Viewer, `-bl`).
- **Decision guide:** single vs. multi-targeting; solution vs. slnx; Release vs. Debug in CI.
- **Pitfalls:** unpinned SDK causing CI drift; Debug builds shipped; ignoring warnings; machine-specific paths; slow restores.
- **Examples:** `global.json`; `Directory.Build.props` with shared settings; reading a binlog.

### 3.2 `dotnet-ops-solution-structure-central-packages`
- **Scope:** repository and solution organization.
- **Core topics:** repo layout (`src/`, `tests/`, `docs/`, `build/`); `Directory.Build.props` for shared properties (nullable, analyzers, language version); Central Package Management (`Directory.Packages.props`, `ManagePackageVersionsCentrally`, transitive pinning); `.editorconfig` and `.gitattributes`/`.gitignore`; solution filters; project reference rules; shared build scripts; naming of assemblies/namespaces; monorepo vs. multi-repo; template creation (`dotnet new` templates) for consistency; keeping props files simple.
- **Pitfalls:** version drift across projects; props files with hidden behavior; circular project references; giant solutions slowing IDEs.

### 3.3 `dotnet-ops-nuget-packaging-and-versioning`
- **Scope:** building and publishing packages and versioning software.
- **Core topics:** SDK-style package metadata, README/license/icon, SemVer and pre-release labels, versioning tools (MinVer, Nerdbank.GitVersioning, GitVersion — compare, verify status), assembly vs. file vs. informational versions, package validation and API compatibility checks, symbol packages and SourceLink, signing, private feeds (Azure Artifacts, GitHub Packages), trusted publishing/API key handling (via CI secrets), deprecation and unlisting, multi-targeted packages and dependency groups, analyzers/source generators packaging, `PackageReference` flags (`PrivateAssets`).
- **Pitfalls:** breaking changes in minor versions; leaking dev dependencies; missing SourceLink; API keys in repo; manual versioning drift.

### 3.4 `dotnet-ops-dependency-management-supply-chain`
- **Scope:** controlling third-party dependency risk.
- **Core topics:** NuGet Audit (`NuGetAudit`, severity levels, `NuGetAuditMode`), `dotnet list package --vulnerable --outdated --deprecated`; Dependabot/Renovate configuration; lock files and package source mapping (mitigating dependency confusion); trusted signers; SBOM generation (CycloneDX, SPDX — verify tooling); license compliance and **license changes in popular OSS libraries** (maintain a watch process); vetting new packages (maintenance, download counts, owners, alternatives); minimizing dependency count; vendoring/private mirrors; update cadence and policies; handling abandoned packages.
- **Decision guide:** Dependabot vs. Renovate; lock files vs. central versions only.
- **Pitfalls:** unmanaged transitive vulnerabilities; auto-merging major updates without tests; using packages with unclear licensing.

### 3.5 `dotnet-ops-ci-github-actions`
- **Scope:** CI/CD for .NET on GitHub Actions.
- **Core topics:** workflow structure (triggers, jobs, matrix across OS/TFM, concurrency groups, permissions least-privilege); `actions/setup-dotnet` and caching (NuGet cache keyed on lock/props files); build–test–pack–publish stages; test result and coverage artifacts; reusable workflows and composite actions; environments, approvals, and OIDC federation to cloud (no long-lived secrets); secrets handling and fork PR safety; pinning actions by SHA; Dependabot for actions; container builds and registry push; release workflows with tags; performance (sharding, cache, path filters); self-hosted runners considerations.
- **Pitfalls:** `pull_request_target` misuse; unpinned third-party actions; broad `GITHUB_TOKEN` permissions; secrets exposed to forks; no cache; flaky tests retried silently.
- **Examples:** a minimal build/test workflow; a release workflow with OIDC deploy (placeholders only).

### 3.6 `dotnet-ops-ci-azure-devops`
- **Scope:** CI/CD for .NET on Azure DevOps (YAML pipelines).
- **Core topics:** YAML pipeline structure (stages/jobs/steps), templates for reuse, variable groups and Key Vault integration, service connections (workload identity federation preferred), environments with approvals/checks, `UseDotNet` task, caching, artifacts, test publishing, Azure Artifacts feeds, deployment jobs, branch policies, classic vs. YAML.
- **Pitfalls:** classic pipelines unmanaged in UI; secrets in variables without masking; over-permissioned service connections.

### 3.7 `dotnet-ops-containers-docker`
- **Scope:** containerizing .NET apps.
- **Core topics:** multi-stage Dockerfiles (SDK build, runtime image), official image variants (runtime vs. aspnet; Alpine, Debian slim, Ubuntu **chiseled**/distroless-style images — verify current tags); non-root user (images' default `APP_UID`), read-only filesystem, port conventions (8080 default since .NET 8), `.dockerignore`, layer caching (restore layer first), SDK container publishing (`dotnet publish /t:PublishContainer` — verify), health checks, graceful shutdown (SIGTERM handling), environment variables and configuration, invariant globalization/ICU in small images, diagnostics tooling in containers, image scanning (Trivy, Defender, Docker Scout), SBOM/provenance and signing, image tagging strategy (immutable tags, digests), registry choice, Docker Compose for local dependencies, resource limits and GC behavior in containers.
- **Decision guide:** Dockerfile vs. SDK container build; chiseled vs. Alpine vs. Debian; AOT vs. JIT in container.
- **Pitfalls:** running as root; `latest` tags; including SDK in runtime image; secrets baked into layers; ignoring container memory limits; large images from missing `.dockerignore`.
- **Examples:** a multi-stage Dockerfile; Compose file for app + database (placeholder credentials via env).

### 3.8 `dotnet-ops-kubernetes-basics`
- **Scope:** deploying .NET services on Kubernetes at an application developer's level.
- **Core topics:** Deployments, Services, Ingress/Gateway API; ConfigMaps/Secrets (and external secret stores); probes (liveness/readiness/startup mapped to health checks); resource requests/limits and .NET GC/threadpool behavior; HPA and KEDA scaling; rolling updates, PodDisruptionBudgets, graceful termination (`terminationGracePeriodSeconds`, `preStop`); Helm vs. Kustomize; namespaces and RBAC basics; running migrations as Jobs; CronJobs for scheduled work; observability agents; local clusters (kind, Docker Desktop); Aspire-to-Kubernetes publishing (verify).
- **Pitfalls:** missing readiness probes; CPU limits causing throttling and thread-pool starvation; secrets in plain ConfigMaps; zero-downtime assumptions without graceful shutdown.

### 3.9 `dotnet-ops-azure-hosting-options`
- **Scope:** choosing and using Azure hosting for .NET.
- **Core topics:** App Service, Container Apps, AKS, Azure Functions (isolated worker model), Static Web Apps (Blazor WASM), VMs; selection matrix by control, cost, scale, ops burden; deployment slots/revisions, scaling rules, VNet integration, managed identity, Key Vault references, Azure SQL/PostgreSQL/Cosmos connectivity, Application Insights, Front Door/Application Gateway, cost awareness.
- **Decision guide:** Container Apps vs. App Service vs. AKS vs. Functions.
- **Pitfalls:** connection strings with passwords instead of managed identity; ignoring cold starts; over-engineering with AKS for simple workloads.

### 3.10 `dotnet-ops-aws-gcp-hosting-notes` (optional)
- Orientation for AWS (Elastic Beanstalk, ECS/Fargate, Lambda with .NET, App Runner) and GCP (Cloud Run, GKE): .NET-specific considerations (Lambda cold start and AOT, Cloud Run container contract, IAM roles over keys). Mark clearly as optional and verify against provider docs.

### 3.11 `dotnet-ops-infrastructure-as-code`
- **Scope:** defining infrastructure in code.
- **Core topics:** Bicep vs. Terraform vs. Pulumi (C#) vs. Aspire/azd publishing (verify); state management and drift; modules and environments (dev/test/prod parity); secrets in IaC (references, not values); `azd` (Azure Developer CLI) templates; plan/preview in PRs; policy as code; least-privilege deployment identities; tagging and naming conventions; cost controls.
- **Contested:** Terraform vs. Bicep vs. Pulumi — criteria (multi-cloud, team language, ecosystem).
- **Pitfalls:** manual portal changes causing drift; state files with secrets; giant monolithic templates.

### 3.12 `dotnet-ops-release-deployment-strategies`
- **Scope:** shipping safely.
- **Core topics:** continuous delivery vs. deployment; environment promotion; trunk-based development with feature flags (link pattern skill); blue/green, canary, rolling, slots/revisions; backward-compatible deployments (expand/contract with schema, API versioning, message schema); smoke tests and post-deploy verification; rollback vs. roll-forward; release notes and changelogs (Conventional Commits, release automation); change approvals proportional to risk; DORA metrics.
- **Pitfalls:** deployments coupled to incompatible schema changes; no automated rollback criteria; long-lived release branches.

### 3.13 `dotnet-ops-database-deployment-pipelines`
- **Scope:** applying schema changes through pipelines (authoring migrations lives in `dotnet-data-migrations`).
- **Core topics:** migration bundle (`dotnet ef migrations bundle`) or idempotent script as a pipeline artifact; separate migration job with its own credentials; gating with review of generated SQL; backward-compatible (expand/contract) sequencing across deployments; running in Kubernetes as a Job/init container (cautions); environment parity; backups and restore verification before destructive changes; ephemeral database per PR (Testcontainers/branching DBs — verify); alternatives (DACPAC, Flyway, DbUp); rollback strategies (forward fix preferred).
- **Pitfalls:** app startup `Migrate()` in multi-instance; migration credentials with excessive rights in the app; migrating before verifying compatibility with the running version.

### 3.14 `dotnet-ops-native-aot-trimming-publish`
- **Scope:** publish options that change runtime characteristics.
- **Core topics:** framework-dependent vs. self-contained; single-file; ReadyToRun; trimming (modes, warnings, annotations) and its effect on reflection; Native AOT (supported app types: console, Minimal APIs with constraints; limitations for EF Core, reflection, dynamic loading — verify current status); size/startup/throughput trade-offs (AOT peak throughput vs. JIT with PGO); cross-compilation limits; testing the published artifact (not just `dotnet run`); container interplay (AOT + chiseled/minimal images); diagnosing trim/AOT warnings; library authors' `IsTrimmable`/`IsAotCompatible`.
- **Decision guide:** JIT vs. ReadyToRun vs. AOT by startup, memory, and compatibility needs.
- **Pitfalls:** testing only in Debug/JIT; ignoring trim warnings; assuming all NuGet packages are AOT-safe.

### 3.15 `dotnet-ops-security-practices`
- **Scope:** operational security for .NET delivery (application-level web security lives in `dotnet-web-security-hardening`).
- **Core topics:** secure SDLC checklist; secret management and scanning (push protection, gitleaks/trufflehog — verify), SAST (CodeQL, Sonar, Roslyn security analyzers), dependency and container scanning, signing artifacts, least privilege for pipelines and runtime identities, hardened base images, network segmentation basics, data protection API key ring persistence, encryption at rest/in transit, logging/audit requirements, threat modeling (STRIDE) lightweight process, incident response basics, compliance pointers (SOC 2/ISO/GDPR) without legal advice.
- **Pitfalls:** long-lived credentials in CI; scanners without triage ownership; "security by obscurity" in config; exposing diagnostic endpoints.

### 3.16 `dotnet-ops-secrets-and-identity-in-cloud`
- **Scope:** replacing secrets with identities.
- **Core topics:** managed identities/workload identity (Azure), IAM roles (AWS), workload identity federation for CI; `DefaultAzureCredential` behavior and ordering (dev vs. prod pitfalls; prefer specific credentials in production — verify guidance); Key Vault/Secrets Manager access patterns and caching; passwordless database connections (Entra auth for SQL/Postgres); rotating secrets; local-dev story (user secrets, `az login`, emulators); Aspire secrets parameters (verify).
- **Pitfalls:** `DefaultAzureCredential` slow probing chains in prod; overbroad role assignments; secrets copied into environment variables long-term; local-dev credentials leaking into images.

### 3.17 `dotnet-ops-upgrade-migration`
- **Scope:** upgrading .NET versions and migrating from .NET Framework.
- **Core topics:** support lifecycle (LTS/STS cadence, end-of-support dates — verify at authoring time); upgrade workflow for minor/major version bumps (read breaking-changes docs, update SDK/global.json, TFMs, package versions, run tests, analyze warnings, performance check); .NET Upgrade Assistant and GitHub Copilot app modernization (verify current tooling); .NET Framework → .NET path (assess with `try-convert`/portability analyzer successors, `netstandard2.0` bridging, Windows compatibility pack, WCF → CoreWCF/gRPC, Web Forms alternatives, EF6 → EF Core, `System.Web` adapters, side-by-side strategy with YARP strangler — link arch skill); config migration (`web.config` → `appsettings`); deployment changes; testing strategy for migrations; staged rollout.
- **Decision guide:** in-place vs. incremental vs. rewrite; target LTS vs. latest STS.
- **Pitfalls:** big-bang upgrades with no tests; ignoring behavioral breaking changes (culture/ICU, `HttpClient`, JSON); upgrading packages and runtime in one commit with no isolation.

### 3.18 `dotnet-ops-debugging-and-diagnostics`
- **Scope:** diagnosing production and development problems.
- **Core topics:** diagnostic tools (`dotnet-counters`, `dotnet-trace`, `dotnet-dump`, `dotnet-gcdump`, `dotnet-monitor`, `dotnet-stack`, PerfView, Visual Studio/Rider profilers, WinDbg/lldb with SOS); symptoms → tool mapping (high CPU, memory growth, thread-pool starvation, deadlocks, slow requests, GC pauses); capturing dumps in containers/Kubernetes (ephemeral containers, diagnostic port sharing); analyzing heap (`dumpheap`, `gcroot`); async stack traces; logging/tracing correlation for investigations; source debugging with SourceLink/symbol servers; debugging tips (conditional breakpoints, tracepoints, Hot Reload, exception settings); crash analysis (unhandled exception dumps via `DOTNET_DbgEnableMiniDump`); privacy of dumps (contain secrets/PII).
- **Pitfalls:** capturing dumps without protecting them; profiling in Debug; attaching in prod without a plan; guessing before measuring.
- **Examples:** a diagnosis flow for thread-pool starvation; capturing a memory dump safely.

### 3.19 `dotnet-ops-monitoring-and-incident-response`
- **Scope:** operating .NET services in production.
- **Core topics:** SLIs/SLOs and error budgets; alert design (symptoms over causes, actionable, low noise); dashboards (RED/USE methods) for ASP.NET Core and runtime metrics (GC, thread pool, exceptions); on-call and runbooks; incident process and blameless postmortems; log retention and cost; synthetic monitoring; capacity planning; chaos/game days (link resilience); audit logging; cost monitoring (FinOps basics).
- **Pitfalls:** alert fatigue; dashboards without ownership; no runbook for known failure modes.

### 3.20 `dotnet-ops-developer-environment-and-productivity`
- **Scope:** local developer setup and productivity.
- **Core topics:** IDE choices (Visual Studio, VS Code + C# Dev Kit, Rider) and criteria; dev containers/Codespaces; Hot Reload and `dotnet watch`; local dependencies via Compose/Aspire; terminal and tooling (`dotnet-tools`, `dotnet-outdated`, `dotnet-ef`); debugging setup; AI coding assistants usage guardrails (review, licensing, secrets) — neutral, no vendor endorsement; documentation habits (README, `CONTRIBUTING`); onboarding scripts; WSL on Windows; Git hooks (Husky.Net/pre-commit) for formatting; keyboard/refactoring habits; Scott Hanselman-style tooling tips (verify attributions).
- **Pitfalls:** "works on my machine" drift; undocumented setup; accepting AI suggestions without review or tests.

### 3.21 `dotnet-ops-source-control-and-branching`
- **Scope:** git workflow for .NET teams.
- **Core topics:** trunk-based vs. GitFlow vs. GitHub Flow (criteria); PR size and review practice (link `dotnet-practice-code-review`); commit message conventions; branch protection and required checks; CODEOWNERS; merge strategies (squash/rebase/merge); handling large files (Git LFS); monorepo practices; handling `.sln`/`.csproj` merge conflicts; tagging and release branches for libraries; secrets removal from history.
- **Contested:** trunk-based vs. GitFlow; squash vs. merge commits.
- **Pitfalls:** long-lived feature branches; unreviewed direct pushes to main; committing build artifacts.

### 3.22 `dotnet-ops-aspire-deployment-pointer`
- Minimal pointer skill: explains that the Aspire AppHost is a development/orchestration model, directs readers to `dotnet-arch-aspire-cloud-native` for model details, and lists verified deployment paths (e.g., `azd`, Container Apps, Kubernetes manifests) only after verification against current docs. No duplicated content.

---

## 4. Cross-Cutting Content Requirements for Every Ops Skill

- **Reproducibility note:** pinned versions, deterministic outputs, how to rerun.
- **Security note:** least privilege, secret handling, supply-chain considerations.
- **Placeholders only:** snippets use `<PLACEHOLDER>` values and environment/secret references; never real credentials, tokens, or tenant IDs.
- **Verification step:** how to confirm the result works (build output, pipeline run, container run, health endpoint, rollback test).
- **Platform split:** generic principle first, then provider-specific examples labeled by provider.
- **Cost/speed trade-offs:** pipeline duration, image size, cloud cost.
- **Version notes:** .NET 8 vs. 10, SDK/tool versions flagged "verify".
- **Rollback/failure behavior:** what happens when the step fails.
- **Link to data/arch/web skills** for application-side behavior (health checks, graceful shutdown, migrations).

---

## 5. Contested Topics in the Ops Area (document all sides)

| Topic | Positions to represent | Deciding criteria |
|---|---|---|
| GitHub Actions vs. Azure DevOps | Ecosystem vs. enterprise integration | Existing tooling, governance |
| Dockerfile vs. SDK container publishing | Control vs. convenience | Customization needs |
| Chiseled/distroless vs. Alpine vs. Debian | Size/security vs. familiarity | Native dependencies, debuggability |
| Native AOT vs. JIT/ReadyToRun | Startup/memory vs. compatibility/throughput | Workload, libraries used |
| Kubernetes vs. Container Apps vs. App Service | Control vs. simplicity | Team ops maturity, scale |
| Bicep vs. Terraform vs. Pulumi | Native vs. multi-cloud vs. real languages | Cloud strategy, skills |
| Migrations at startup vs. pipeline step vs. bundle | Convenience vs. safety | Instance count, rollout style |
| Trunk-based vs. GitFlow | Speed vs. release control | Release cadence, maturity |
| Squash vs. merge vs. rebase | Linear history vs. fidelity | Team preference, tooling |
| Central package management vs. per-project | Consistency vs. flexibility | Solution size |
| Dependabot vs. Renovate | Integration vs. configurability | Platform, monorepo needs |
| Versioning tools (MinVer vs. NBGV vs. GitVersion) | Simplicity vs. features | Branching model |
| AI assistants in dev workflow | Productivity vs. risk | Policy, licensing, review rigor |
| Roll-forward vs. rollback | Speed vs. safety | Data changes, release practice |
| Self-hosted vs. hosted runners/agents | Control vs. maintenance | Security, cost, network access |

---

## 6. Sources to Research (starting points)

- **Official:** Microsoft Learn (.NET CLI, MSBuild, containers, diagnostics, Native AOT, deployment, Azure hosting, GitHub Actions for Azure), .NET blog and .NET docker images repository (`dotnet/dotnet-docker`) for image guidance, NuGet docs, GitHub Docs (Actions, security), Azure DevOps docs, Kubernetes docs, OpenTelemetry docs, OWASP DevSecOps guidance, .NET support policy page.
- **Community (verify attribution before naming):**
  - Scott Hanselman — tooling and productivity.
  - Andrew Lock — Docker, ASP.NET Core hosting, build tooling posts.
  - Khalid Abuhakmeh — EF Core migrations, tooling, JetBrains content.
  - Richard Lander — .NET container images and runtime deployment.
  - Nick Chapsas, Milan Jovanović — CI/CD and project setup walkthroughs.
  - Tim Corey — practical introductory material.
  - Kevin Gosse, Sasha Goldshtein, Stephen Cleary — diagnostics and concurrency debugging.
  - Jeremy D. Miller — build/test automation practices from Marten/Wolverine repos (verify).
- **Books:** *Continuous Delivery* (Humble/Farley), *Accelerate* (Forsgren et al.), *The Phoenix Project/DevOps Handbook*, *Site Reliability Engineering* (Google), *Release It!* (Nygard), *Pro .NET Memory Management* (Kokosa) for diagnostics context.

---

## 7. Authoring Order for the Ops Area

1. `sdk-cli-and-build` → `solution-structure-central-packages` → `source-control-and-branching`
2. `ci-github-actions` (and/or `ci-azure-devops`) → `dependency-management-supply-chain`
3. `containers-docker` → `database-deployment-pipelines` → `release-deployment-strategies`
4. `security-practices` → `secrets-and-identity-in-cloud`
5. `azure-hosting-options` → `infrastructure-as-code` → `kubernetes-basics`
6. `debugging-and-diagnostics` → `monitoring-and-incident-response`
7. `nuget-packaging-and-versioning` → `native-aot-trimming-publish`
8. `upgrade-migration` → `developer-environment-and-productivity` → `aws-gcp-hosting-notes` (optional) → `aspire-deployment-pointer`

---

## 8. Bundle Mapping for Ops Skills

(Names must resolve against the registry.)

| Bundle | Ops skills included |
|---|---|
| cloud-native-deploy | containers-docker, ci-github-actions (or azure-devops), kubernetes-basics or azure-hosting-options, infrastructure-as-code, release-deployment-strategies, secrets-and-identity-in-cloud, monitoring-and-incident-response |
| web-api-starter | sdk-cli-and-build, solution-structure-central-packages |
| web-api-secure | security-practices, secrets-and-identity-in-cloud, dependency-management-supply-chain |
| legacy-modernization | upgrade-migration, ci-github-actions (or azure-devops), source-control-and-branching |
| efcore-performance-tuning | debugging-and-diagnostics |
| high-performance-dotnet | debugging-and-diagnostics, native-aot-trimming-publish |
| async-and-concurrency | debugging-and-diagnostics (deadlock/starvation analysis) |
| testing-foundation | ci-github-actions (test stages), database-deployment-pipelines (optional) |
| beginner-path | sdk-cli-and-build, developer-environment-and-productivity, source-control-and-branching |
| code-review-pass | dependency-management-supply-chain (checks), security-practices (checks) |
| modular-monolith | solution-structure-central-packages |

---

## 9. Router Keywords (seed list)

`dotnet CLI`, `dotnet build`, `dotnet publish`, `global.json`, `MSBuild`, `Directory.Build.props`, `Directory.Packages.props`, `central package management`, `binlog`, `multi-targeting`, `NuGet`, `package`, `SemVer`, `MinVer`, `Nerdbank.GitVersioning`, `GitVersion`, `SourceLink`, `NuGet audit`, `Dependabot`, `Renovate`, `SBOM`, `supply chain`, `license`, `GitHub Actions`, `workflow`, `Azure DevOps`, `pipeline`, `YAML pipeline`, `CI`, `CD`, `OIDC`, `Docker`, `Dockerfile`, `container`, `chiseled`, `Alpine`, `Compose`, `PublishContainer`, `Kubernetes`, `Helm`, `probe`, `HPA`, `KEDA`, `Azure App Service`, `Container Apps`, `AKS`, `Azure Functions`, `AWS Lambda`, `Cloud Run`, `Bicep`, `Terraform`, `Pulumi`, `azd`, `blue/green`, `canary`, `deployment slot`, `rollback`, `migration bundle`, `Native AOT`, `trimming`, `ReadyToRun`, `single-file`, `managed identity`, `DefaultAzureCredential`, `Key Vault`, `secret scanning`, `CodeQL`, `upgrade`, `Upgrade Assistant`, `.NET Framework migration`, `breaking changes`, `dotnet-dump`, `dotnet-trace`, `dotnet-counters`, `memory leak`, `high CPU`, `thread pool starvation`, `SLO`, `alerting`, `runbook`, `dev container`, `Hot Reload`, `git workflow`, `trunk-based`, `branch protection`.

---

## 10. Overlap Ownership Map (avoid duplicate content)

| Topic | Canonical owner | Pointer from |
|---|---|---|
| Aspire application model | `dotnet-arch-aspire-cloud-native` | aspire-deployment-pointer, kubernetes-basics |
| EF migrations authoring | `dotnet-data-migrations` | database-deployment-pipelines |
| Web app security controls (headers, CSRF, CORS) | `dotnet-web-security-hardening` | security-practices |
| Security testing | `dotnet-test-security-testing` | security-practices |
| Health checks and graceful shutdown (app side) | `dotnet-web-health-checks-and-diagnostics`, `dotnet-web-hosting-and-startup` | containers-docker, kubernetes-basics |
| Observability design | `dotnet-arch-observability` | monitoring-and-incident-response |
| CI quality gates (coverage, mutation) | `dotnet-test-quality-gates-ci` | CI skills |
| Analyzers/style | `csharp-code-style-naming-analyzers` | sdk-cli-and-build, solution-structure |
| Feature flags | `dotnet-pattern-feature-flags-strategy-config` | release-deployment-strategies |
| Strangler migration pattern | `dotnet-arch-migration-strangler` | upgrade-migration |
| Benchmarking and load testing | testing-area skills | debugging-and-diagnostics |
| Code review practice | `dotnet-practice-code-review` | source-control-and-branching |
| Memory/GC internals | `csharp-memory-performance` | debugging-and-diagnostics |

---

## 11. Acceptance Checklist (Ops Area)

- [ ] Each skill has frontmatter, scope, decision guide, pitfalls, examples, checklist, sources.
- [ ] All pipeline/Docker/IaC snippets use placeholders; no real secrets, tokens, tenant or subscription IDs.
- [ ] Commands, image tags, action versions, and tool flags verified against current docs and dated.
- [ ] Contested topics in §5 each appear in at least one decision guide, with criteria rather than a verdict.
- [ ] Support-lifecycle and end-of-support dates verified at authoring time.
- [ ] Each deployment-related skill states rollback/failure behavior and a verification step.
- [ ] Supply-chain controls (audit, pinned actions, signed/trusted sources) covered.
- [ ] Overlap ownership (§10) reflected in the registry; no duplicated guidance.
- [ ] Router keywords and registry metadata supplied for every skill.
