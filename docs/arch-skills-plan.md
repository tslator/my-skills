# Plan: `arch-skills` subject area

Status: draft for approval. Source inventory: `docs/software_architecture_diagramming_skills.md`
(81 rows, 16 classifications). Target: **77 skills in 18 classifications** under
`arch-skills/` with `arch-` slug prefixes. Tracked in epic `my-skills-rea` (see Progress log).

## Decisions

1. **One subject area.** `check_skills.py` requires every slug reference in a
   `SKILL.md` and every `Depends-on` entry in `taxonomy.csv` to resolve inside a
   single `<subject>-skills/` area. Notation, tooling, rendering infrastructure,
   and validation all cross-reference each other constantly, so they must share
   one area. Tool names (Mermaid, PlantUML, UMLet, Graphviz, D2, diagrams.net,
   Excalidraw, Archi, Kroki) stay *classifications*, never separate areas.
2. **`arch-` slug prefix.** Rejected `diagram-` because prose tokens like
   `diagram-as-code` or `diagram-types` would be read as slugs by the reference
   scanner; `arch-` collisions are rarer (audit planned prose for `arch-linux`
   before wave 1). The area covers more than diagram artifacts (validation,
   licensing, rendering infra), so "architecture" is the honest subject word.
3. **Slug derivation rule.** Drop the leading verb (`Create`, `Author`, `Define`,
   `Select`, `Render`, `Operate`, `Validate`, `Manage`, `Build`, `Maintain`,
   `Apply`, `Design`, `Extract`, `Translate`, `Generate`, `Diagnose`, `Choose`,
   `Support`, `Separate`, `Review`, `Optimize`, `Integrate`), kebab-case the
   remaining noun phrase, lowercase acronyms:
   "Create C4 container views" → `arch-c4-container-views`;
   "Define diagram purpose and audience" → `arch-diagram-purpose`;
   "Operate a self-hosted Kroki renderer" → `arch-kroki-renderer`.
4. **Corrected inventory.** The source doc's 81 rows become 77 after four merges
   (below) and the added orchestrator:
   - UMLet *Author* + *Maintain palettes* → `arch-umlet-authoring` (merge);
   - UMLet *Validate semantics and portability* → folded into
     `arch-validate-notation-semantics` (drop);
   - UML *composite structure* + *object snapshots* →
     `arch-composite-and-object-diagrams` (merge; both niche);
   - *Separate architecture model from presentation* → folded into
     `arch-translate-diagram-tech` (drop; too theoretical to trigger cleanly).
5. **Global free/open-source policy stated once.** The repeated "free/open-source
   only" clause in ~15 source descriptions is replaced by a "Global requirements"
   preamble in the spec doc; the policy lives in skill bodies only in
   `arch-tooling-selection` and `arch-asset-licensing`.
6. **Ship the spine first.** `taxonomy.csv` carries all 77 rows with final
   formula descriptions; only wave 1 is `ready`, the rest are `planned`.
   `planned` rows satisfy slug references without a directory (the
   `web-skills`/`c-skills` precedent), so the routing graph is valid from day one.
7. **`Depends-on` stays nearly empty** — routing is done by
   `Not for … (see slug)`, never by `Depends-on`. Only true prerequisites:
   `arch-c4-plantuml` → `arch-plantuml`; the orchestrator → planning layer.
   The graph must stay a DAG (validator rejects cycles).
8. **PlantUML is the primary UML tool; Mermaid is the fallback** (added
   2026-11-29). Mermaid renders only a subset of UML (sequence, class, state,
   ER) and cannot express component, deployment, use case, or composite
   structure. `arch-tooling-selection` owns the policy: PlantUML primary for
   UML-family views, Mermaid used only when PlantUML is unavailable (no Java
   runtime, no pinned jar, no Kroki backend) *and* the view stays inside the
   Mermaid subset. The subset boundary is a hard rule, not a suggestion.

## Routing contract (three layers)

- **Planning layer** (`arch-diagram-purpose`, `arch-evidence-model`,
  `arch-viewpoints`, `arch-tooling-selection`, `arch-acceptance-criteria`) owns
  *deciding*; routes to everything else.
- **Notation/view layer** (C4, UML, ER, DFD, deployment, security, embedded
  views) owns *semantics*: what elements and arrows mean, what belongs in the
  view, what must not be conflated.
- **Tool layer** (Mermaid, PlantUML, UMLet, Graphviz, D2, diagrams.net,
  Excalidraw, Archi, Kroki, rendering infra) owns *syntax, rendering, version
  pinning, export mechanics*.

Routing rule (verbatim for the spec doc): *If the request names a diagram kind,
the notation skill drives and cites the tool skill for syntax. If it names a
tool, the tool skill drives and cites the notation skill for semantics. If
neither is determinable, the planning skills route first.*

## Validator constraints that shape the taxonomy

- Slugs must start with `arch-`; frontmatter `name` equals the directory name;
  every description needs `. Covers ` and `. Not for ` clauses.
- Length 60–120 lines per skill. `arch-diagram-workflow` must be added to
  `ORCHESTRATORS` in `scripts/check_skills.py` (exempt from length and the full
  formula).
- Add `arch-skills` to `IGNORE_TOKENS` (the scanner matches `arch-[a-z0-9-]+`,
  so the area name itself would trip it). Audit prose for other false-positive
  tokens as they appear; extend `IGNORE_TOKENS` only when actually used.
- `install` skips rows whose `Status` is `planned`, so the full 77-row spine can
  ship before the skills exist. Rows flip to `ready` only once the directory
  passes validation.
- `Depends-on` must stay a DAG.
- Write `taxonomy.csv` **without a BOM** (the `python-skills` BOM silently
  renames its header; do not copy that).

## Boundary contracts to settle while authoring

Each row below has more than one candidate owner; the description must name the
single owner so adjacent skills never double-trigger.

| Concern | Owners | Split rule |
|---|---|---|
| Sequence diagrams | `arch-sequence-diagrams` vs `arch-mermaid-design-diagrams` / `arch-plantuml` | semantics vs syntax per tool |
| C4 views | `arch-c4-*` vs `arch-c4-plantuml` vs `arch-mermaid-architecture` | notation owns view content; tool skills own macro/include setup |
| ER diagrams | `arch-er-diagrams` vs Mermaid-ER / PlantUML | same pattern as sequence |
| Flowcharts | `arch-activity-diagrams` vs `arch-mermaid-flowcharts` | UML activity semantics vs Mermaid flowchart syntax |
| Dependency graphs | `arch-package-diagrams` vs `arch-graphviz` | cycle/coupling analysis vs DOT layout |
| Trust boundaries | `arch-network-trust-zones` vs `arch-threat-model-dfd` | zones own topology; threat model owns annotations |
| Deployment | `arch-uml-deployment-views` vs `arch-cloud-topology-views` vs `arch-kubernetes-views` | UML nodes vs cloud-generic vs k8s-specific |
| Rendering output | every tool skill vs `arch-validate-syntax-rendering` | tools produce; validation skill gates |
| Kroki vs native CLIs | `arch-kroki-renderer` vs per-tool render skills | gateway vs native invocation |
| Templates vs conventions | `arch-templates-style-libs` vs `arch-visual-conventions` | conventions own the rules; templates own packaged artifacts |
| Diagram generation | `arch-generate-from-inputs` vs `arch-physical-schema-diagrams` | generic pipeline vs schema-specific |
| Component views | `arch-c4-component-views` vs `arch-component-interface-diagrams` | C4 notation vs UML component notation |
| Assumption review | `arch-review-assumptions` vs `arch-evidence-model` | extraction owns provenance at creation; review audits it later |

## Classification map (77 rows)

Origin: `src` = row kept from the source doc, `merge` = partition/merge of source
rows, `new` = addition.

### Workflow orchestration (1)

| Slug | Scope | Origin |
|---|---|---|
| arch-diagram-workflow | Orchestrates purpose → evidence → viewpoints → tooling → acceptance → author → validate; profiles: explain, review, document, generate-from-code | new |

### Diagram planning and scope (5)

| Slug | Scope | Origin |
|---|---|---|
| arch-diagram-purpose | Architectural question, audience, decision to support, required detail | src |
| arch-evidence-model | Extract elements/relationships/boundaries from requirements, code, config, docs; confirmed facts vs assumptions | src |
| arch-viewpoints | Choose context/logical/development/runtime/deployment/data viewpoints; no silent abstraction mixing | src |
| arch-tooling-selection | Match semantics, editing, automation, output needs to free/open-source tools; owns the FOSS-only policy | src |
| arch-acceptance-criteria | Required elements, relationship meanings, source/render formats, target viewer, readability and validation checks | src |

### Architecture structure (5)

| Slug | Scope | Origin |
|---|---|---|
| arch-c4-landscape-context | Systems, people, external dependencies, boundaries; landscape vs single-system context | src |
| arch-c4-container-views | Applications, services, data stores, communication; C4 container ≠ OS container | src |
| arch-c4-component-views | Decompose one container; preserve parent-view identities | src |
| arch-layered-ports-adapters | Layers, ports, adapters, dependency direction; allowed deps vs observed violations | src |
| arch-domain-context-maps | Bounded contexts, ownership, upstream/downstream; domain ≠ deployment boundary | src |

### UML structural design (4)

| Slug | Scope | Origin |
|---|---|---|
| arch-class-diagrams | Classes, interfaces, visibility, multiplicity, inheritance, association/aggregation/composition | src |
| arch-package-diagrams | Namespaces, modules, imports, dependency direction; cycles and coupling | src |
| arch-component-interface-diagrams | Components, provided/required interfaces, ports, connectors | src |
| arch-composite-and-object-diagrams | Internal parts/ports/connectors of a classifier; instance snapshots at a moment | merge |

### Behavior and interaction (5)

| Slug | Scope | Origin |
|---|---|---|
| arch-sequence-diagrams | Lifelines, ordered calls, activation, async messages, alternatives, failure paths | src |
| arch-activity-diagrams | Control flow, guards, parallel branches, lanes; UML activity vs informal flowchart | src |
| arch-state-machine-diagrams | States, events, guards, transitions, hierarchical/concurrent states | src |
| arch-use-case-diagrams | Actors, scope, goals, include/extend; goals not implementation workflows | src |
| arch-concurrency-views | Processes, threads, queues, locks, synchronization points; races and deadlock risks | src |

### Data and information design (5)

| Slug | Scope | Origin |
|---|---|---|
| arch-er-diagrams | Entities, attributes, relationships, cardinality; conceptual vs logical | src |
| arch-physical-schema-diagrams | Tables, keys, constraints from verified schema; never invent names | src |
| arch-data-flow-diagrams | External entities, processes, stores, flows; balanced decomposition | src |
| arch-data-lineage-views | Origins, transformations, destinations, ownership, retention/classification | src |
| arch-persistence-replication-views | Storage ownership, caches, replicas, partitions, read/write paths, consistency | src |

### Distributed systems and integration (5)

| Slug | Scope | Origin |
|---|---|---|
| arch-service-api-views | Service responsibilities, API boundaries, protocols, sync vs async | src |
| arch-event-driven-views | Producers, consumers, brokers, topics, queues; delivery/ordering assumptions | src |
| arch-saga-views | Transaction scopes, orchestration/choreography, compensations, idempotency | src |
| arch-resilience-views | Timeouts, retries, circuit breakers, bulkheads, fallbacks; policy vs observed | src |
| arch-protocol-views | Handshakes, ordering, correlation, acks, error exchanges | src |

### Deployment and infrastructure (5)

| Slug | Scope | Origin |
|---|---|---|
| arch-uml-deployment-views | Artifacts and execution environments on nodes/devices; artifacts vs instances | src |
| arch-cloud-topology-views | Compute, storage, networking, regions with generic/licensed symbols | src |
| arch-kubernetes-views | Images, workloads, pods, services, ingress, namespaces at chosen abstraction | src |
| arch-network-trust-zones | Segments, routing boundaries, gateways, firewalls; no secrets | src |
| arch-availability-recovery-views | Redundancy, failover, replication, backup, fault domains; RPO/RTO only when supplied | src |

### Security architecture (3)

| Slug | Scope | Origin |
|---|---|---|
| arch-threat-model-dfd | DFD annotated with trust boundaries and entry points for threat analysis | src |
| arch-identity-flows | Principals, IdPs, token exchanges, credential boundaries; no credentials shown | src |
| arch-sensitive-data-overlays | Classification, encryption boundaries, key management, audit paths via legends | src |

### Embedded and real-time software design (3)

| Slug | Scope | Origin |
|---|---|---|
| arch-hw-sw-allocation-views | Services/drivers/firmware on processors, cores, devices; software stays central | src |
| arch-task-interrupt-views | Tasks, ISRs, shared resources, IPC, priorities; execution-context assumptions | src |
| arch-timing-lifecycle-views | Startup/shutdown, periodic behavior, deadlines; illustrative vs measured timing | src |

### Mermaid authoring and rendering (5)

| Slug | Scope | Origin |
|---|---|---|
| arch-mermaid-flowcharts | Stable ids, subgraphs, labeled edges, styles, legends | src |
| arch-mermaid-design-diagrams | Sequence/class/state/ER in pinned Mermaid version + Markdown host constraints | src |
| arch-mermaid-architecture | Native architecture/C4 syntax only after version check; flowchart fallback | src |
| arch-mermaid-rendering | Local/headless CLI rendering to SVG/PNG/PDF; browser and font deps | src |
| arch-mermaid-host-compatibility | Parser errors, escaping, security settings, renderer-version drift | src |

### UMLet authoring and rendering (2)

| Slug | Scope | Origin |
|---|---|---|
| arch-umlet-authoring | Text-configured elements, palettes, custom elements (review Java before running); retain native source | merge |
| arch-umlet-rendering | Export via UMLet CLI workflow or self-hosted Kroki UMLet backend | src |

### Other free/open-source authoring tools (7)

| Slug | Scope | Origin |
|---|---|---|
| arch-plantuml | Supported UML structural/behavioral diagrams; local rendering deps; textual source | src |
| arch-c4-plantuml | C4-PlantUML macros; pin and vendor includes for offline rendering | src |
| arch-graphviz | DOT, clusters, layout engines; dependency/call/topology graphs | src |
| arch-d2 | Declarative views, containers, labeled connections; FOSS layout engines only | src |
| arch-diagrams-net | diagrams.net/draw.io precise editing; editable native source; export readability | src |
| arch-excalidraw | Exploratory sketches; editable source; label informal notation | src |
| arch-archimate-archi | Archi tool for ArchiMate application/technology views | src |

### Rendering and execution infrastructure (5)

| Slug | Scope | Origin |
|---|---|---|
| arch-kroki-renderer | Self-hosted rendering gateway; verify each backend and format separately | src |
| arch-reproducible-rendering | Pin versions, runtimes, layout engines, fonts, templates | src |
| arch-offline-rendering | Vendor includes/fonts/assets; no unintended network; no confidential source to public endpoints | src |
| arch-export-formats | SVG/PNG/PDF selection per medium; verify per backend | src |
| arch-render-diagnostics | Syntax errors, missing deps, timeouts, missing glyphs; never present unverified output | src |

### Visual communication and layout (4)

| Slug | Scope | Origin |
|---|---|---|
| arch-visual-conventions | Shapes, line styles, arrow meanings, legends; data vs control vs dependency vs containment | src |
| arch-layout-routing | Crossings, bends, alignment, grouping; layout must not change meaning | src |
| arch-accessible-diagrams | Typography, contrast, non-color-only distinctions, captions, text alternatives | src |
| arch-large-diagrams | Progressive detail, linked views, filters, shared identities | src |

### Validation and architectural consistency (5)

| Slug | Scope | Origin |
|---|---|---|
| arch-validate-syntax-rendering | Parse and render with pinned tool/version; outputs exist, nonempty, legible | src |
| arch-validate-notation-semantics | Notation rules, arrow direction, multiplicity, containment; absorbs UMLet validation | merge |
| arch-validate-cross-view | Reconcile names, interfaces, boundaries, deployment mappings across views | src |
| arch-validate-implementation-evidence | Compare against code/schemas/manifests; record evidence and unresolved diffs | src |
| arch-review-assumptions | Speculative elements, stale elements, missing evidence; proposed vs current-state | src |

### Interoperability and reusable assets (3)

| Slug | Scope | Origin |
|---|---|---|
| arch-translate-diagram-tech | Map concepts across tools; document unsupported constructs; absorbs model/presentation separation | merge |
| arch-templates-style-libs | Reusable templates with FOSS renderers; conventions and compatibility | src |
| arch-asset-licensing | License checks for tools, engines, plugins, fonts, stencils; owns FOSS-only enforcement | src |

### Documentation and lifecycle automation (5)

| Slug | Scope | Origin |
|---|---|---|
| arch-diagram-docs-integration | Embed source blocks or artifacts in Markdown/doc builds; captions, links, alternatives | src |
| arch-diagram-source-control | Version sources and assets; semantic changes vs layout noise | src |
| arch-render-automation | CI rendering with FOSS tooling; fail on render errors; regression comparison | src |
| arch-generate-from-inputs | Schema/manifest/source analysis into diagrams; provenance; static vs runtime | src |
| arch-current-future-state | Ownership, review status, decisions, migration stages; label current/proposed/transitional/retired | src |

**Total: 77 rows across 18 classifications.** Largest group 7 (other tools);
no group exceeds the python/c per-group ceiling of 9.

## Waves

Every slug appears in exactly one wave. Wave 0 makes the whole graph valid;
waves 1–9 turn `planned` rows into `ready` skills. Each wave is a bead; each
skill inside a wave may be expanded into per-skill child beads.

| Wave | Theme | Skills |
|---|---|---|
| 0 | Spine: spec-doc revision (title, global requirements, routing section, consolidation record, slug column), `taxonomy.csv` (77 rows, final formula descriptions), `check_skills.py` (`ORCHESTRATORS`, `IGNORE_TOKENS`) | 0 |
| 1 | Planning core + Mermaid path | arch-diagram-purpose, arch-evidence-model, arch-viewpoints, arch-tooling-selection, arch-acceptance-criteria, arch-mermaid-flowcharts, arch-mermaid-design-diagrams, arch-mermaid-architecture, arch-mermaid-rendering, arch-mermaid-host-compatibility |
| 2 | Architecture structure | arch-c4-landscape-context, arch-c4-container-views, arch-c4-component-views, arch-layered-ports-adapters, arch-domain-context-maps |
| 3 | UML structural + behavioral | arch-class-diagrams, arch-package-diagrams, arch-component-interface-diagrams, arch-composite-and-object-diagrams, arch-sequence-diagrams, arch-activity-diagrams, arch-state-machine-diagrams, arch-use-case-diagrams, arch-concurrency-views |
| 4 | Data + distributed systems | arch-er-diagrams, arch-physical-schema-diagrams, arch-data-flow-diagrams, arch-data-lineage-views, arch-persistence-replication-views, arch-service-api-views, arch-event-driven-views, arch-saga-views, arch-resilience-views, arch-protocol-views |
| 5 | Deployment + security + embedded | arch-uml-deployment-views, arch-cloud-topology-views, arch-kubernetes-views, arch-network-trust-zones, arch-availability-recovery-views, arch-threat-model-dfd, arch-identity-flows, arch-sensitive-data-overlays, arch-hw-sw-allocation-views, arch-task-interrupt-views, arch-timing-lifecycle-views |
| 6 | Other tools + UMLet | arch-plantuml, arch-c4-plantuml, arch-graphviz, arch-d2, arch-diagrams-net, arch-excalidraw, arch-archimate-archi, arch-umlet-authoring, arch-umlet-rendering |
| 7 | Rendering infrastructure + validation | arch-kroki-renderer, arch-reproducible-rendering, arch-offline-rendering, arch-export-formats, arch-render-diagnostics, arch-validate-syntax-rendering, arch-validate-notation-semantics, arch-validate-cross-view, arch-validate-implementation-evidence, arch-review-assumptions |
| 8 | Visual communication + interoperability + docs automation | arch-visual-conventions, arch-layout-routing, arch-accessible-diagrams, arch-large-diagrams, arch-translate-diagram-tech, arch-templates-style-libs, arch-asset-licensing, arch-diagram-docs-integration, arch-diagram-source-control, arch-render-automation, arch-generate-from-inputs, arch-current-future-state |
| 9 | Orchestrator and close-out | arch-diagram-workflow |

Wave 1 first because every later skill's `Not for` pointers reference the
planning layer, and Mermaid was the default renderer in this environment at
planning time (superseded by decision 8: PlantUML is now the primary UML tool,
Mermaid the fallback).
Waves 2–5 are the notation layer (30 skills) — a shippable subject area on its
own once waves 6–7 add at least one tool path and the validation gate. The
orchestrator is last because its Profiles section names skills that must already
exist.

## Per-skill recipe

1. Create `arch-skills/<slug>/SKILL.md` from `SKILL_TEMPLATE.md`.
2. Copy the frontmatter `description` verbatim from the taxonomy
   `Brief description` column (it already follows the formula).
3. Write the `Out (see other skills):` line first — it is the contract with the
   adjacent skills named in the boundary table above.
4. Notation skills: trigger on the diagram kind; `Not for` names the tool skills
   for syntax. Tool skills: trigger on the tool name or "text-to-diagram
   source"; `Not for` names the notation skills for semantics. Every
   `Not for … (see slug)` must be reciprocal — verify both directions.
5. Keep the source doc's "distinguish X from Y" guardrails — they migrate into
   the skill's **Rules** section, not the description.
6. 60–120 lines. Cross-references by slug only; check every `arch-` token in
   prose against the taxonomy before committing.
7. Flip the row `planned` → `ready`, then run `python3 scripts/check_skills.py`.

## Acceptance

- `python3 scripts/check_skills.py` passes with `arch-skills/` present.
- `python3 scripts/install_skills.py install --subject arch --dry-run` lists the
  `ready` slugs; `--group "<Classification>"` resolves the new groups.
- `python3 scripts/install_skills.py catalog` includes the area in
  `dist/catalog/index.json`.
- README § Current subject areas lists `arch-skills/` with the final count.
- No `planned` row is referenced by a `ready` skill in a way that leaves a
  dangling `see` pointer once the wave is flipped.
- Reciprocal-pointer audit: every `Not for … (see slug)` has a matching
  back-pointer in the referenced skill.

## Recorded subtopics (not separate skills)

Custom UMLet Java elements → `arch-umlet-authoring`. Font and glyph failures →
`arch-render-diagnostics`. Markdown-host escaping quirks →
`arch-mermaid-host-compatibility`. Kubernetes Helm/Kustomize source analysis →
`arch-generate-from-inputs`. Key-management detail → `arch-sensitive-data-overlays`.
Formal verification of protocols/timing → out of scope; views only.

## Out of scope for v1

Proprietary tools and free tiers (Lucidchart, draw.io hosted, PlantUML hosted
rendering as the only path); formal model checking and proof tools; business
process (BPMN) authoring beyond flowchart/activity overlap; IT asset management
modeling; generating interactive web viewers.

## Progress log

| Wave | Bead | State | Notes |
|---|---|---|---|
| 0 Spine | `my-skills-rea.1` | closed | spec-doc revision + taxonomy.csv + validator edits |
| 1 Planning + Mermaid | `my-skills-rea.2` | closed | 10 skills |
| 2 Architecture structure | `my-skills-rea.3` | closed | 5 skills |
| 3 UML | `my-skills-rea.4` | closed | 9 skills |
| 4 Data + distributed | `my-skills-rea.5` | closed | 10 skills |
| 5 Deployment + security + embedded | `my-skills-rea.6` | closed | 11 skills |
| 6 Other tools + UMLet | `my-skills-rea.7` | closed | 9 skills |
| 7 Rendering infra + validation | `my-skills-rea.8` | closed | 10 skills |
| 8 Visual + interop + docs | `my-skills-rea.9` | closed | 12 skills |
| 9 Orchestrator | `my-skills-rea.10` | closed | arch-diagram-workflow |
| Policy change | `my-skills-shk` | closed | PlantUML primary for UML views, Mermaid fallback (decision 8); touched arch-tooling-selection, arch-plantuml, arch-mermaid-design-diagrams, arch-diagram-workflow + both docs |
