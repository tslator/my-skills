# .NET & C# Skills Collection — Professional Practice Sub-Blueprint

Expands §4.8 of `dotnet-skills-blueprint.md`. Input for an AI agent authoring the **practice-area skills**: the human and process side of .NET engineering (code review, maintainability, library selection, learning paths, documentation, estimation, communication). It defines the skill set, per-skill scope, key content points, contested topics, pitfalls, and sources. It does not contain the skills themselves. Follow the template, naming, and registry rules in the main blueprint and router document (area prefix: `practice`).

Unlike the technical areas, practice skills are **judgment-heavy and less version-bound**. They must be framed as heuristics and checklists with explicit trade-offs, not rules. Verify any factual claims (library licensing, certification details, program names) at authoring time.

---

## 1. Area Principles

1. **Heuristics, not laws.** Practice guidance is context-dependent; each skill states when it applies and when it does not.
2. **Evidence over opinion.** Prefer research (DORA/Accelerate, code review studies) and well-sourced practitioner experience over assertion; mark opinion as opinion.
3. **Respect people.** Review, feedback, and mentoring skills emphasize kindness, clarity, and psychological safety.
4. **Operate on the real codebase.** Review and maintainability skills must be usable by an agent against actual diffs and repositories, producing concrete, prioritized findings.
5. **Project conventions first.** Team agreements, `.editorconfig`, ADRs, and existing architecture outrank a skill's defaults.
6. **Never invent authority.** No fabricated quotes, certifications, or claims about named experts; attributions must be verifiable.
7. **Neutral on vendors.** Library/tool selection skills teach evaluation criteria, not brand loyalty; any named recommendations carry dates and caveats.
8. **Beginner-friendly where intended.** Learning-path skills use plain language and a stepwise progression (the Tim Corey-style practical approach is a research source, not a text to copy).

---

## 2. Skill Set Overview

| # | Skill name (proposed) | Depends on | Primary voices / sources to consult |
|---|---|---|---|
| 1 | `dotnet-practice-code-review` | — | Google Engineering Practices (code review), Microsoft Engineering Playbook, Jimmy Bogard, Zoran Horvat, Scott Hanselman |
| 2 | `dotnet-practice-maintainable-code` | — | Robert C. Martin, Mark Seemann (*Code That Fits in Your Head*), Zoran Horvat, Jon Skeet, Martin Fowler |
| 3 | `dotnet-practice-choosing-libraries` | — | Microsoft Learn, NuGet docs, Scott Hanselman, community post-mortems on license changes |
| 4 | `dotnet-practice-learning-paths` | — | Tim Corey, Microsoft Learn, Scott Hanselman, Nick Chapsas, Julie Lerman (Pluralsight) |
| 5 | `dotnet-practice-project-templates-and-starter-kits` | 4 | Tim Corey, Milan Jovanović, Steve "Ardalis" Smith, Jason Taylor, Microsoft templates |
| 6 | `dotnet-practice-technical-debt-and-legacy-triage` | 2 | Martin Fowler, Michael Feathers, Zoran Horvat, Ward Cunningham |
| 7 | `dotnet-practice-documentation-and-adrs` | — | Michael Nygard, Simon Brown (C4), Diátaxis framework, Microsoft Learn |
| 8 | `dotnet-practice-estimation-and-planning` | — | Steve McConnell, Vasco Duarte, Jeff Patton (story mapping), Zoran Horvat? (verify), Mark Seemann |
| 9 | `dotnet-practice-pairing-mentoring-feedback` | 1 | Google/Atlassian guidance, Kent Beck, Tim Corey (teaching), Scott Hanselman |
| 10 | `dotnet-practice-technical-interviews-and-skill-growth` | 4 | Industry career guides, Scott Hanselman (interview questions), Microsoft Learn certifications (verify) |
| 11 | `dotnet-practice-open-source-contribution-and-oss-usage` | 3 | GitHub docs, dotnet/runtime contribution guide, Jeremy D. Miller, Jimmy Bogard (OSS maintainer experiences), Khalid Abuhakmeh |
| 12 | `dotnet-practice-api-and-library-authoring-etiquette` | 3 | Framework Design Guidelines, Jon Skeet, Andrew Arnott |
| 13 | `dotnet-practice-performance-investigation-workflow` | 2 | Stephen Toub, Marc Gravell, Adam Sitnik |
| 14 | `dotnet-practice-incident-postmortem-and-bug-triage` | — | Google SRE, Etsy/Atlassian postmortem guides, Stephen Cleary (debugging async) |
| 15 | `dotnet-practice-ai-assisted-development-guardrails` | 1 | Microsoft/GitHub guidance, OWASP LLM Top 10, community practitioners |
| 16 | `dotnet-practice-team-conventions-and-working-agreements` | 1, 2 | Spotify/ThoughtWorks engineering handbooks, `.editorconfig` and ADR practices |
| 17 | `dotnet-practice-accessibility-and-inclusive-ui` (optional) | — | W3C WCAG, Microsoft accessibility docs, Blazor accessibility docs |
| 18 | `dotnet-practice-ethics-privacy-licensing-basics` | 3 | GDPR/OSS license primers (not legal advice), Microsoft Learn privacy docs |

Notes:
- Skill 1 owns review *process and checklists*; domain-specific checks link out to the technical skills (async, EF Core, security, etc.).
- Skill 2 owns readability/maintainability heuristics; refactoring mechanics are owned by `csharp-refactoring-and-code-smells`.
- Skills 17 and 18 are optional/orientation skills; they must not give legal advice.
- Estimation (8), interviews (10), and mentoring (9) are optional if the collection stays strictly technical; keep them only if the owner wants a career/process layer.

---

## 3. Per-Skill Specifications

Each spec lists: **Scope**, **Core guidance topics**, **Decision guide**, **Pitfalls**, **Examples to include**, **Review checklist items**.

### 3.1 `dotnet-practice-code-review`
- **Scope:** reviewing .NET changes (human PRs or agent-performed reviews) and responding to reviews.
- **Core topics:**
  - Purpose of review (correctness, design, maintainability, knowledge sharing, risk); what automation should catch (formatting, analyzers) so humans focus on design and logic.
  - Reviewer procedure: understand intent → review tests first → high-level design → details → risk areas → summarize with prioritized findings (blocking vs. suggestion vs. nit).
  - PR size and structure; author checklist (self-review, description, screenshots, test evidence, migration notes, rollback plan).
  - **.NET-specific review checklist** (each item links to the owning skill): nullable annotations; async correctness and cancellation; disposal; exception handling; LINQ/EF query shapes (N+1, tracking, projections); DI lifetimes; configuration/secrets; logging templates and PII; authorization on new endpoints; input validation and DTO use; concurrency/thread safety; time handling (`TimeProvider`/UTC); API compatibility; migration safety; test quality (behavior-focused, deterministic); performance claims backed by benchmarks.
  - Comment style: specific, actionable, kind, with rationale; ask questions before asserting; distinguish preference from defect; avoiding bike-shedding.
  - Reviewing AI-generated code (link skill 15): verify behavior, tests, hallucinated APIs, license/secret risks.
  - Review of tests, migrations, pipelines, and IaC changes.
  - Turnaround expectations and unblocking strategies; resolving disagreements (escalation, ADRs, deferring to conventions).
- **Output format guidance for agent-run reviews:** findings grouped by severity; each with file/line, issue, why it matters, suggested fix; separate section for questions and positive notes; no claims about tests run unless actually run.
- **Decision guide:** block vs. suggest; synchronous (pairing) vs. asynchronous review; when to request a design discussion instead of line comments.
- **Pitfalls:** nitpicking style that tools should enforce; rubber-stamping large PRs; reviewing only the diff without context; hostile tone; approving without running/reading tests; scope creep demands.
- **Examples:** three sample comments (good, vague, harsh) with rewrites; a severity-ranked findings list for a small diff.
- **Review checklist items:** the checklist above, formatted as a reusable table.

### 3.2 `dotnet-practice-maintainable-code`
- **Scope:** writing code that future readers can understand and change.
- **Core topics:** readability as the primary goal; naming (intent-revealing, domain language); small cohesive methods/classes vs. dogmatic limits (e.g., the "80/24 rule" and cyclomatic complexity heuristics from Seemann — verify attribution); comments (why vs. what; XML docs for public APIs); consistent structure and discoverability; limiting nesting (guard clauses, early return); avoiding boolean flags and temporal coupling; cohesion and coupling; explicit over implicit; deleting dead code and unused abstractions; cognitive complexity metrics (analyzers) as signals; code organization (feature folders, namespaces); managing complexity budget (YAGNI); making code easy to test and change; reading code as a skill (tracing, using the debugger); "boring technology" and consistency over novelty; examples of refactoring toward clarity.
- **Decision guide:** abstraction vs. duplication (rule of three); comment vs. rename; big method vs. split.
- **Contested:** method length limits, DRY vs. WET, comment philosophy, var usage, regions (generally discouraged — verify team convention).
- **Pitfalls:** clever code; speculative generality; naming by implementation; over-splitting into tiny indirection; stale comments.
- **Examples:** before/after of a hard-to-read method; naming improvements.

### 3.3 `dotnet-practice-choosing-libraries`
- **Scope:** evaluating and selecting NuGet packages and frameworks.
- **Core topics:**
  - Evaluation criteria: fit and necessity (can the BCL do it?), maintenance activity, release cadence, issue responsiveness, bus factor and ownership, license (and history of license changes), security record, documentation, API stability and SemVer discipline, download trends (with caveats), transitive dependency weight, AOT/trimming compatibility, target framework support, community adoption, commercial support, exit strategy/lock-in.
  - Process: shortlist → spike/proof of concept → compare against criteria → document decision (ADR, link skill 7) → wrap behind a thin boundary only when justified (avoid wrappers for stability's sake).
  - Handling **license and ownership changes** in popular libraries (several widely used .NET OSS libraries moved to commercial or dual licensing in recent years — the agent must verify the current state of any named library at authoring time and not rely on memory): monitoring strategy, pinning, fork/alternative evaluation, budgeting.
  - Build vs. buy vs. adopt OSS; first-party Microsoft options vs. third-party; sponsoring OSS maintainers; vetting security (NuGet audit, signed packages; link ops supply-chain skill).
  - Category cheat-sheets with *criteria*, not endorsements: mocking, assertions, mapping, validation, mediator/messaging, ORM/micro-ORM, logging, resilience, serialization, UI component libraries, PDF/Excel libraries (license-sensitive), identity servers.
- **Decision guide:** BCL vs. library; library vs. hand-rolled small utility; wrapper vs. direct use.
- **Pitfalls:** adopting by popularity alone; depending on abandoned packages; unnoticed license changes; heavyweight libraries for tiny needs; wrapping everything "in case we switch."
- **Examples:** an evaluation scorecard template; an ADR for a library choice.

### 3.4 `dotnet-practice-learning-paths`
- **Scope:** guiding learners (beginner → professional) through C#/.NET.
- **Core topics:** staged path: (1) C# fundamentals (types, control flow, collections, methods, OOP basics, LINQ), tooling (SDK, IDE, Git, debugging); (2) building apps (console → web API → data with EF Core/SQL → testing); (3) intermediate (async, DI, configuration, logging, architecture basics, Blazor or MVC/Razor); (4) professional (patterns, architecture, CI/CD, cloud, security, performance); learning by projects (project ideas at each stage with acceptance criteria); how to read documentation and source code; using AI tools as a tutor without outsourcing understanding; exercises/katas sources; community and learning resources (Microsoft Learn, official docs, practical course creators such as Tim Corey, Pluralsight authors like Julie Lerman, YouTube/blog educators — verify each resource still exists and note paid vs. free); portfolio building; typical misconceptions to unlearn; assessment checkpoints per stage; mapping stages to the collection's skills for next-step guidance.
- **Output behavior for an agent:** ask about current level and goal if unclear, propose a time-boxed plan, link to relevant skills, avoid overwhelming with tools.
- **Decision guide:** web vs. desktop vs. mobile vs. games vs. cloud as a first track; Blazor vs. Razor Pages vs. JS framework for the first UI.
- **Pitfalls:** tutorial hell; learning every framework at once; skipping fundamentals (HTTP, SQL, Git); copy-paste without understanding.

### 3.5 `dotnet-practice-project-templates-and-starter-kits`
- **Scope:** evaluating and using templates/starters (not the architecture deep dives).
- **Core topics:** built-in `dotnet new` templates; popular community templates/solutions (Clean Architecture templates, modular monolith samples, eShop reference apps, Aspire starter — verify currency); how to assess a template (what it includes, what it forces, maintenance, license); trimming templates to need; creating an organization template (`dotnet new` template authoring, repo templates, scaffolding via source generators); keeping templates current; sample/reference apps for learning vs. production foundations.
- **Pitfalls:** adopting a heavy template for a trivial app; leaving unused demo code; templates that are never upgraded; cargo-cult structure.

### 3.6 `dotnet-practice-technical-debt-and-legacy-triage`
- **Scope:** deciding what to fix, when, and how in an existing codebase.
- **Core topics:** types of debt (deliberate/inadvertent, prudent/reckless); making debt visible (inventory, metrics: change frequency × complexity "hotspots", code coverage gaps, analyzers, dependency age); prioritization (risk, cost of delay, change hotspots); the boy-scout rule; refactoring budgets; strangler and incremental modernization (link arch/ops skills); characterization tests (link testing); communicating debt to non-technical stakeholders; when to rewrite (rarely) vs. refactor; decommissioning; dependency upgrades as debt; architectural erosion detection via fitness tests.
- **Output:** a prioritized debt register template.
- **Pitfalls:** big-bang rewrites; refactoring untested hotspots without safety nets; debt tickets that never get scheduled; fixing low-risk, low-change code first.

### 3.7 `dotnet-practice-documentation-and-adrs`
- **Scope:** documentation that stays useful (ADR mechanics are also in `dotnet-arch-decisions-fitness-tests`; this skill owns documentation practice, and links there for ADR specifics).
- **Core topics:** documentation types (Diátaxis: tutorials, how-to, reference, explanation); README essentials (what, why, how to run/test, architecture overview, contribution); ADR habit (short, dated, status); C4 diagrams and diagrams-as-code (Mermaid, Structurizr, PlantUML); XML docs and API reference generation (DocFX); changelogs and release notes; runbooks; docs-next-to-code; keeping docs current (review checklists, link checking, ownership); onboarding docs; commenting policy; writing for the reader.
- **Pitfalls:** documentation that duplicates code; diagrams nobody updates; wiki sprawl; missing "how to run locally."

### 3.8 `dotnet-practice-estimation-and-planning` (optional)
- **Scope:** pragmatic planning for .NET teams.
- **Core topics:** estimation as uncertainty communication (ranges, confidence); slicing work into vertical slices (link arch skill); spikes and timeboxes; risk-first planning (integration, data migration, performance unknowns); Definition of Done including tests, observability, and migration steps; dependencies and critical paths; NoEstimates/flow-based alternatives (cycle time, throughput); communicating trade-offs (scope, time, quality); avoiding commitments the agent cannot make for the user (the agent drafts, the human decides).
- **Contested:** story points vs. time estimates vs. no estimates.
- **Pitfalls:** single-point estimates; estimating without slicing; ignoring operational work.

### 3.9 `dotnet-practice-pairing-mentoring-feedback` (optional)
- **Scope:** collaboration practices.
- **Core topics:** pair/mob programming styles (driver-navigator, ping-pong TDD) and when each helps; mentoring conversations, explaining code at the learner's level; giving/receiving feedback (SBI model, nonviolent phrasing); onboarding new .NET developers (30/60/90 plan with tasks mapped to skills); knowledge-sharing (brown bags, ADRs, internal docs); psychological safety; remote collaboration.
- **Pitfalls:** pairing as supervision; vague feedback; knowledge silos.

### 3.10 `dotnet-practice-technical-interviews-and-skill-growth` (optional)
- **Scope:** career growth and assessment framed around .NET skills.
- **Core topics:** skill matrices by level (junior/mid/senior/staff) mapped to this collection's areas; designing fair technical interview questions and exercises for .NET roles (practical, job-relevant, time-boxed); preparing for interviews as a candidate (core topics with the skill links; system design basics); certifications (Microsoft certification landscape changes — verify current programs before naming); portfolio, blogging, speaking, OSS as growth channels; avoiding trivia-based assessments. Must not generate or leak proprietary interview question banks.
- **Pitfalls:** whiteboard trivia; assessing memorization of syntax; ignoring collaboration skills.

### 3.11 `dotnet-practice-open-source-contribution-and-oss-usage` (optional)
- **Scope:** participating in .NET OSS responsibly.
- **Core topics:** finding good first issues (`dotnet/runtime`, `dotnet/aspnetcore`, `dotnet/efcore`, ecosystem libraries); contribution workflow (fork, branch, tests, CLA, PR etiquette); reading contribution guides and code of conduct; writing good issues (repro, expected/actual, environment, minimal sample); responding to maintainers; sponsorship and funding; corporate OSS usage policies; maintainer burnout awareness; handling forks/licensing; being a courteous consumer (searching existing issues, no demands).
- **Pitfalls:** drive-by large PRs without discussion; issues without repro; entitlement toward maintainers.

### 3.12 `dotnet-practice-api-and-library-authoring-etiquette` (optional; complements `csharp-api-design-public-surface`)
- **Scope:** social and lifecycle aspects of publishing libraries.
- **Core topics:** semantic versioning promises; deprecation policy and communication; changelog discipline; supporting multiple TFMs and policy for dropping old ones; handling breaking changes with migration guides; issue triage and support boundaries; security disclosure policy (`SECURITY.md`); contributor docs; governance and licensing choice basics (MIT/Apache-2.0 vs. copyleft vs. source-available; not legal advice); sustainability (sponsorship, dual licensing considerations).
- **Pitfalls:** silent breaking changes; abandoning without notice; unclear license.

### 3.13 `dotnet-practice-performance-investigation-workflow`
- **Scope:** the *process* for performance work (techniques are in memory/performance, EF performance, web performance, and benchmarking skills).
- **Core topics:** define the goal and metric (latency percentile, throughput, allocation, cost); reproduce and baseline; profile before changing (tool selection by symptom, link ops diagnostics); form hypotheses; change one thing at a time; verify with benchmarks/load tests; guard against regressions (CI perf checks, alerts); record findings; know when "fast enough" is reached; communicate trade-offs (complexity vs. gains); avoid cargo-cult optimizations.
- **Pitfalls:** optimizing the wrong thing; trusting micro-benchmarks for system behavior; no baseline; leaving complex optimizations without comments or tests.

### 3.14 `dotnet-practice-incident-postmortem-and-bug-triage`
- **Scope:** handling defects and production issues as a team practice (technical diagnostics in ops skills).
- **Core topics:** bug report quality (repro steps, expected/actual, environment, logs); triage (severity × impact × frequency); reproduce-first debugging method; bisecting (git bisect); writing a failing test before the fix; hotfix vs. normal flow; blameless postmortems (timeline, contributing factors, what went well, action items with owners); tracking recurring failure classes; communicating status; closing the loop with tests/alerts/docs.
- **Pitfalls:** fixing symptoms; no regression test; blame culture; action items never completed.

### 3.15 `dotnet-practice-ai-assisted-development-guardrails`
- **Scope:** safe, effective use of AI assistants (and agents) in .NET work. Vendor-neutral.
- **Core topics:** where assistants help (boilerplate, tests, explanations, migration drafts, first-pass reviews) and where they fail (hallucinated APIs and package names, outdated .NET versions, subtle concurrency/security bugs, confident wrong answers); verification habits (compile, run tests, read generated code, check docs for APIs, check package existence and license before adding); prompt hygiene (provide target version, constraints, conventions; never paste secrets or proprietary data into untrusted tools); license/provenance considerations (verify, no legal advice); reviewing AI-generated diffs (link skill 1); keeping changes small and test-covered; avoiding over-reliance for learning (link learning paths); supply-chain risks from hallucinated/typosquatted packages; recording AI usage per team policy; agent-specific guardrails (least-privilege access, no destructive commands without confirmation, no secret echo, confirm file overwrites).
- **Pitfalls:** merging unreviewed generated code; adding dependencies suggested by a model without vetting; leaking secrets into prompts; trusting generated tests that assert implementation.

### 3.16 `dotnet-practice-team-conventions-and-working-agreements`
- **Scope:** establishing and maintaining team-level standards.
- **Core topics:** what to standardize (formatting via `.editorconfig`, analyzers severity, branching, review rules, Definition of Done, architecture decisions, testing norms, naming, logging conventions, error handling approach); how to decide (lightweight RFC/ADR, time-boxed discussion, "disagree and commit"); documenting in the repo (`CONTRIBUTING.md`, `AGENTS.md`-style instructions for AI agents — keep concise and accurate); evolving conventions; enforcing through tooling instead of review comments; onboarding to conventions; exceptions process.
- **Pitfalls:** unenforced guidelines; style wars; conventions copied from other teams without fit; stale documents.

### 3.17 `dotnet-practice-accessibility-and-inclusive-ui` (optional)
- **Scope:** accessibility basics for .NET UI (Blazor/Razor/MAUI/WPF).
- **Core topics:** WCAG principles (POUR), semantic HTML and ARIA in Blazor/Razor, keyboard navigation and focus management in interactive components, color contrast, form labeling and error messages, screen reader testing basics, automated checks (axe via Playwright — link testing skill), accessibility in MAUI/WPF (automation properties), legal/regulatory pointers (verify; not legal advice), accessible components in libraries.
- **Pitfalls:** div-based buttons; focus traps; reliance on color alone; accessibility only as a final audit.

### 3.18 `dotnet-practice-ethics-privacy-licensing-basics`
- **Scope:** orientation on privacy-by-design and licensing hygiene (not legal advice).
- **Core topics:** data minimization, consent, retention, deletion/export support in data models (link data and web skills), PII in logs/telemetry, encryption and access controls, GDPR/CCPA awareness at a developer-action level; OSS license categories (permissive, weak/strong copyleft, source-available) and compatibility basics; tracking third-party licenses (SBOM, license scanners — link ops supply-chain); attribution requirements; handling customer data in test and AI tooling; responsible-AI considerations at a high level.
- **Mandatory disclaimer pattern:** each skill output must advise consulting qualified legal/compliance counsel for decisions.
- **Pitfalls:** logging personal data; copying code with incompatible licenses; assuming "public on GitHub" means free to use.

---

## 4. Cross-Cutting Content Requirements for Every Practice Skill

- **Context statement:** team size, domain, and organizational factors that change the advice.
- **Checklist or template deliverable:** each skill provides at least one reusable artifact (review checklist, evaluation scorecard, debt register, learning plan, postmortem template).
- **Agent behavior guidance:** how an AI agent should apply the skill (ask-first vs. act, what to avoid doing unilaterally, how to present findings).
- **Tone guidance:** respectful, specific, constructive.
- **Evidence labeling:** distinguish researched findings, widely held practice, and personal opinion.
- **No fabricated authority:** no invented statistics, quotes, or expert endorsements.
- **Links to technical skills** rather than restating them.
- **Privacy:** no real personal data, employer names, or proprietary material in examples.

---

## 5. Contested Topics in the Practice Area (document all sides)

| Topic | Positions to represent | Deciding criteria |
|---|---|---|
| Method/class length limits | Strict limits vs. cohesion over size | Readability, team convention |
| DRY vs. duplication | Reuse vs. coupling | Rule of three, change rate |
| Comment density | Self-documenting code vs. explanatory comments | Public API vs. internal, "why" content |
| Review gatekeeping | Blocking reviews vs. post-merge/trust-based | Risk, team maturity, regulatory needs |
| PR size | Small PRs vs. cohesive larger changes | Review latency, CI cost |
| Pairing/mobbing vs. async review | Real-time collaboration vs. flexibility | Team distribution, task type |
| Estimation | Story points vs. time ranges vs. no estimates | Stakeholder needs, predictability |
| Build vs. buy vs. OSS | Control vs. speed vs. cost | Core vs. generic capability |
| Wrapping third-party libraries | Isolation vs. YAGNI | Likelihood of change, license risk |
| Template adoption | Speed vs. imposed structure | Project size, team experience |
| Rewrite vs. incremental modernization | Clean slate vs. risk control | Business continuity, code health |
| Certification value | Credential vs. practical skill | Career context |
| AI assistant usage | Productivity vs. quality/security risk | Policy, review rigor |
| Interview style | Algorithmic vs. practical vs. take-home | Role needs, candidate experience |
| Logging/analytics privacy | Observability vs. data minimization | Regulation, risk |

---

## 6. Sources to Research (starting points)

- **Official / institutional:** Google Engineering Practices documentation (code review), Microsoft Engineering Fundamentals Playbook, Microsoft Learn (learning paths, certifications, .NET docs), DORA research and *Accelerate*, Diátaxis documentation framework, W3C WCAG, OWASP guidance (including LLM-related risks), GitHub Docs (community standards, OSS contribution), Open Source Initiative license list, SPDX.
- **Community (verify attribution before naming):**
  - Tim Corey — structured learning content, practical beginner-to-professional guidance.
  - Scott Hanselman — career, tooling, interview and productivity commentary.
  - Mark Seemann — *Code That Fits in Your Head*, maintainability heuristics.
  - Zoran Horvat — refactoring and design reasoning; teaching style.
  - Jimmy Bogard — OSS maintenance experience, pragmatic architecture and review perspectives.
  - Jeremy D. Miller — long-running OSS maintainer perspectives.
  - Julie Lerman — teaching and community leadership; learning resources on data access.
  - Jon Skeet — API design and community Q&A practices.
  - Milan Jovanović, Nick Chapsas, Steve "Ardalis" Smith, Khalid Abuhakmeh, Derek Comartin — practical team-level guidance.
- **Books:** *Code That Fits in Your Head* (Seemann), *Clean Code* and *The Clean Coder* (Martin; note community criticism for balance), *A Philosophy of Software Design* (Ousterhout), *Refactoring* (Fowler), *Working Effectively with Legacy Code* (Feathers), *The Pragmatic Programmer*, *Software Engineering at Google*, *Accelerate*, *Peopleware*, *The Manager's Path*.

---

## 7. Authoring Order for the Practice Area

1. `code-review` → `maintainable-code` → `team-conventions-and-working-agreements`
2. `choosing-libraries` → `documentation-and-adrs` → `technical-debt-and-legacy-triage`
3. `learning-paths` → `project-templates-and-starter-kits`
4. `performance-investigation-workflow` → `incident-postmortem-and-bug-triage`
5. `ai-assisted-development-guardrails`
6. Optional: `ethics-privacy-licensing-basics` → `api-and-library-authoring-etiquette` → `open-source-contribution-and-oss-usage`
7. Optional: `pairing-mentoring-feedback` → `estimation-and-planning` → `technical-interviews-and-skill-growth` → `accessibility-and-inclusive-ui`

---

## 8. Bundle Mapping for Practice Skills

(Names must resolve against the registry.)

| Bundle | Practice skills included |
|---|---|
| code-review-pass | code-review, maintainable-code, team-conventions-and-working-agreements, ai-assisted-development-guardrails (when reviewing generated code) |
| beginner-path | learning-paths, project-templates-and-starter-kits, maintainable-code (intro), ai-assisted-development-guardrails (learner section) |
| legacy-modernization | technical-debt-and-legacy-triage, documentation-and-adrs, code-review |
| web-api-starter | project-templates-and-starter-kits, choosing-libraries (optional) |
| clean-or-slice-new-solution | documentation-and-adrs, choosing-libraries, team-conventions-and-working-agreements |
| high-performance-dotnet | performance-investigation-workflow |
| efcore-performance-tuning | performance-investigation-workflow |
| async-and-concurrency | incident-postmortem-and-bug-triage (debugging method) |
| cloud-native-deploy | incident-postmortem-and-bug-triage |
| testing-foundation | code-review (test review), team-conventions-and-working-agreements |
| web-api-secure | ethics-privacy-licensing-basics, ai-assisted-development-guardrails |
| blazor-app | accessibility-and-inclusive-ui (optional) |

---

## 9. Router Keywords (seed list)

`code review`, `pull request`, `PR review`, `review checklist`, `nitpick`, `feedback`, `maintainability`, `readability`, `clean code`, `naming`, `complexity`, `cyclomatic`, `technical debt`, `legacy code`, `hotspot`, `rewrite`, `library selection`, `which library`, `NuGet package`, `license change`, `commercial license`, `open source`, `alternatives to`, `evaluate package`, `learn C#`, `beginner`, `where to start`, `learning path`, `roadmap`, `tutorial`, `portfolio`, `template`, `starter`, `boilerplate`, `reference app`, `documentation`, `README`, `ADR`, `C4`, `Mermaid`, `DocFX`, `runbook`, `estimation`, `planning`, `story points`, `pairing`, `mentoring`, `onboarding`, `interview`, `career`, `certification`, `contribute`, `open source contribution`, `issue report`, `performance investigation`, `profiling workflow`, `postmortem`, `incident`, `bug triage`, `regression`, `AI assistant`, `Copilot`, `generated code`, `hallucination`, `conventions`, `working agreement`, `accessibility`, `WCAG`, `ARIA`, `GDPR`, `privacy`, `PII`, `license compliance`.

---

## 10. Overlap Ownership Map (avoid duplicate content)

| Topic | Canonical owner | Pointer from |
|---|---|---|
| Refactoring mechanics and smells | `csharp-refactoring-and-code-smells` (or registry-chosen owner) | maintainable-code, technical-debt |
| ADR format and fitness tests | `dotnet-arch-decisions-fitness-tests` | documentation-and-adrs, choosing-libraries |
| Dependency/supply-chain security | `dotnet-ops-dependency-management-supply-chain` | choosing-libraries, ai-assisted-development-guardrails |
| Style/analyzers enforcement | `csharp-code-style-naming-analyzers` | code-review, team-conventions |
| Technical checks inside reviews | owning technical skills (async, EF Core, web security, etc.) | code-review |
| Legacy testing techniques | `dotnet-test-legacy-characterization` | technical-debt |
| Upgrade/migration execution | `dotnet-ops-upgrade-migration`, `dotnet-arch-migration-strangler` | technical-debt |
| Debugging/diagnostic tooling | `dotnet-ops-debugging-and-diagnostics` | incident-postmortem, performance-investigation |
| Performance techniques and benchmarking | language/data/web/testing performance skills | performance-investigation-workflow |
| Library API design | `csharp-api-design-public-surface` | api-and-library-authoring-etiquette |
| Branching/PR workflow mechanics | `dotnet-ops-source-control-and-branching` | code-review, team-conventions |
| Accessibility testing | `dotnet-test-e2e-ui-blazor` | accessibility-and-inclusive-ui |
| Learning resources per technical topic | each technical skill's "Sources" section | learning-paths |

---

## 11. Acceptance Checklist (Practice Area)

- [ ] Each skill has frontmatter, scope, decision guide, pitfalls, examples, checklist/template, sources.
- [ ] Every skill delivers at least one reusable artifact (checklist, scorecard, register, plan, template).
- [ ] Heuristics are framed with context and trade-offs; contested topics in §5 each appear in at least one decision guide with criteria rather than a verdict.
- [ ] Review skill includes .NET-specific checks that link to owning skills, and defines an agent output format with severity ranking.
- [ ] Library-selection skill requires verification of current licensing/maintenance and does not rely on memory for named libraries.
- [ ] Learning resources and certifications were verified to exist at authoring time, with paid/free noted.
- [ ] Legal/privacy skills include the "not legal advice; consult qualified counsel" disclaimer.
- [ ] No fabricated quotes, statistics, or expert endorsements; attributions verified or omitted.
- [ ] AI-guardrail skill includes secret-handling, dependency-vetting, and verification rules.
- [ ] Overlap ownership (§10) reflected in the registry; no duplicated guidance.
- [ ] Router keywords and registry metadata supplied for every skill.
