# Software Architecture Diagramming Skills — Source Inventory

This is the source inventory for the `arch-skills/` subject area. The
authoritative plan — slug derivation, boundary contracts, waves, and the final
formula descriptions — is `docs/arch-skills-plan.md` (epic `my-skills-rea`);
the machine-readable inventory is `arch-skills/taxonomy.csv`. This document
keeps the original short descriptions for provenance; the `Slug` column maps
each row to its final skill.

## Global requirements

- **Free/open-source only.** Every tool, layout engine, plugin, font, stencil,
  and icon must be free/open-source. Proprietary products, free tiers, trials,
  and paid-only extensions are excluded. The policy is stated once here;
  `arch-tooling-selection` and `arch-asset-licensing` own enforcement.
- **PlantUML primary, Mermaid fallback.** PlantUML is the primary renderer
  for UML-family views; Mermaid covers only a UML subset (sequence, class,
  state, ER) and is used when PlantUML is unavailable. `arch-tooling-selection`
  owns the policy.
- **Evidence over invention.** Diagrams derived from existing systems cite
  evidence; assumptions are labeled, never silently reconciled.
- **Verified output.** Rendered output is checked with the pinned tool and
  version before it is presented as successful.

## Routing contract (three layers)

- **Planning layer** (`arch-diagram-purpose`, `arch-evidence-model`,
  `arch-viewpoints`, `arch-tooling-selection`, `arch-acceptance-criteria`) owns
  *deciding*; it routes to everything else.
- **Notation/view layer** (C4, UML, ER, DFD, deployment, security, embedded
  views) owns *semantics*: what elements and arrows mean, what belongs in the
  view, what must not be conflated.
- **Tool layer** (Mermaid, PlantUML, UMLet, Graphviz, D2, diagrams.net,
  Excalidraw, Archi, Kroki, rendering infrastructure) owns *syntax, rendering,
  version pinning, export mechanics*.

Routing rule: *If the request names a diagram kind, the notation skill drives
and cites the tool skill for syntax. If it names a tool, the tool skill drives
and cites the notation skill for semantics. If neither is determinable, the
planning skills route first.*

## Consolidation record

The original inventory had 81 rows; four merges and one addition produce the
final 77:

| Source rows | Result |
|---|---|
| UMLet *Author* + *Maintain palettes and custom elements* | `arch-umlet-authoring` |
| UMLet *Validate semantics and portability* | folded into `arch-validate-notation-semantics` |
| UML *composite structure* + *object and configuration snapshots* | `arch-composite-and-object-diagrams` |
| *Separate architecture model from presentation* | folded into `arch-translate-diagram-tech` |
| — (new) | `arch-diagram-workflow` orchestrator |

## Inventory (77 rows)

| Classification | Skill | Slug | Description |
| --- | --- | --- | --- |
| Workflow orchestration | Diagram workflow orchestrator | arch-diagram-workflow | Orchestrates purpose → evidence → viewpoints → tooling → acceptance → authoring → validation; profiles: explain, review, document, generate-from-code. |
| Diagram planning and scope | Define diagram purpose and audience | arch-diagram-purpose | Identify the architectural question, intended readers, decision to support, and required detail before selecting a notation or renderer. |
| Diagram planning and scope | Extract an evidence-based architecture model | arch-evidence-model | Identify elements, relationships, boundaries, and constraints from supplied requirements, source code, configuration, and documentation; distinguish confirmed facts from assumptions. |
| Diagram planning and scope | Select viewpoints and abstraction levels | arch-viewpoints | Choose context, logical, development, runtime, deployment, or data viewpoints; avoid mixing abstraction levels without explicit notation. |
| Diagram planning and scope | Select notation and free/open-source tooling | arch-tooling-selection | Match diagram semantics, editing needs, automation, and output requirements to free/open-source tools; exclude proprietary free tiers, trials, and paid-only extensions. |
| Diagram planning and scope | Define diagram acceptance criteria | arch-acceptance-criteria | Specify required elements, relationship meanings, source format, render format, target viewer, readability checks, and validation expectations. |
| Architecture structure | Create C4 system landscape and context views | arch-c4-landscape-context | Show software systems, people, external dependencies, ownership, and system boundaries; separate landscape scope from a single-system context. |
| Architecture structure | Create C4 container views | arch-c4-container-views | Show applications, services, and data stores with responsibilities and communication paths; distinguish a C4 container from an operating-system container. |
| Architecture structure | Create C4 component views | arch-c4-component-views | Decompose one container into components with responsibilities, interfaces, and dependencies while preserving parent-view identities. |
| Architecture structure | Create layered and ports-and-adapters views | arch-layered-ports-adapters | Visualize layers, ports, adapters, and dependency direction; distinguish allowed dependencies from observed violations. |
| Architecture structure | Create domain boundary and context maps | arch-domain-context-maps | Show bounded contexts, ownership, upstream/downstream relationships, and integration boundaries without treating domain boundaries as deployment boundaries. |
| UML structural design | Create class diagrams | arch-class-diagrams | Model classes, interfaces, attributes, operations, visibility, multiplicity, inheritance, realization, association, aggregation, and composition where supported by the chosen tool. |
| UML structural design | Create package and dependency diagrams | arch-package-diagrams | Show namespaces, packages, modules, imports, and dependency direction; identify cycles and inappropriate coupling. |
| UML structural design | Create component and interface diagrams | arch-component-interface-diagrams | Show software components, provided and required interfaces, ports, and connectors using notation supported by the selected UML tool. |
| UML structural design | Create composite structure and object diagrams | arch-composite-and-object-diagrams | Represent internal parts, ports, and connectors for a classifier, and concrete instances, links, and relevant state at a defined moment; select a tool that supports the required notation rather than approximating silently. |
| Behavior and interaction | Create sequence diagrams | arch-sequence-diagrams | Show lifelines, ordered calls, replies, activation, asynchronous messages, alternatives, loops, and failure paths where supported. |
| Behavior and interaction | Create activity diagrams and flowcharts | arch-activity-diagrams | Represent control flow, decisions, guards, parallel branches, joins, and responsibility lanes; distinguish UML activity semantics from informal flowcharts. |
| Behavior and interaction | Create state machine diagrams | arch-state-machine-diagrams | Model states, events, guards, transitions, actions, and hierarchical or concurrent states where supported; mark entry and exit behavior explicitly. |
| Behavior and interaction | Create use case diagrams | arch-use-case-diagrams | Show actors, system scope, goals, and appropriate include or extend relationships without substituting implementation workflows for user goals. |
| Behavior and interaction | Create concurrency and synchronization views | arch-concurrency-views | Depict processes, threads, queues, locks, scheduling assumptions, and synchronization points; expose races and deadlock risks without implying formal proof. |
| Data and information design | Create conceptual and logical ER diagrams | arch-er-diagrams | Show entities, attributes, relationships, optionality, and cardinality; distinguish conceptual concepts from logical schema structures. |
| Data and information design | Create physical schema diagrams | arch-physical-schema-diagrams | Generate table, key, constraint, and relationship views from verified schema definitions; do not invent table or column names. |
| Data and information design | Create data-flow diagrams | arch-data-flow-diagrams | Model external entities, processes, stores, and directed data flows using a consistent DFD notation and balanced decomposition levels. |
| Data and information design | Create data lineage and transformation views | arch-data-lineage-views | Show data origins, transformations, destinations, ownership, and relevant retention or classification annotations. |
| Data and information design | Create persistence and replication views | arch-persistence-replication-views | Represent storage ownership, caches, replicas, partitions, and read/write paths; annotate consistency assumptions and synchronization boundaries. |
| Distributed systems and integration | Create service and API interaction views | arch-service-api-views | Show service responsibilities, API boundaries, protocols, call direction, and synchronous versus asynchronous interactions. |
| Distributed systems and integration | Create event-driven architecture views | arch-event-driven-views | Model producers, consumers, brokers, topics, queues, subscriptions, and event routes; identify delivery and ordering assumptions. |
| Distributed systems and integration | Create transaction and saga views | arch-saga-views | Show transaction scopes, orchestration or choreography, compensating actions, idempotency boundaries, and partial-failure paths. |
| Distributed systems and integration | Create resilience and failure-path views | arch-resilience-views | Visualize timeouts, retries, circuit breakers, bulkheads, fallbacks, and recovery flows; distinguish intended policy from observed behavior. |
| Distributed systems and integration | Create protocol and message-exchange views | arch-protocol-views | Document handshakes, message ordering, correlation, acknowledgments, and error exchanges with sequence or state notation. |
| Deployment and infrastructure | Create UML deployment views | arch-uml-deployment-views | Map software artifacts and execution environments onto nodes and devices; label communication paths and distinguish artifacts from running instances. |
| Deployment and infrastructure | Create cloud and on-premises topology views | arch-cloud-topology-views | Show compute, storage, networking, regions, availability boundaries, and dependencies using generic symbols or appropriately licensed assets. |
| Deployment and infrastructure | Create container and Kubernetes views | arch-kubernetes-views | Show images, workloads, pods, services, ingress, namespaces, and configuration dependencies at an explicitly chosen abstraction level. |
| Deployment and infrastructure | Create network and trust-zone views | arch-network-trust-zones | Represent network segments, routing boundaries, entry points, gateways, firewalls, and permitted communication paths without disclosing secrets. |
| Deployment and infrastructure | Create availability and recovery views | arch-availability-recovery-views | Show redundancy, failover, replication, backup, restoration dependencies, and fault domains; label recovery objectives only when supplied. |
| Security architecture | Create threat-model data-flow views | arch-threat-model-dfd | Annotate processes, stores, external entities, entry points, and trust boundaries to support structured threat analysis. |
| Security architecture | Create identity and authorization flows | arch-identity-flows | Show principals, identity providers, token exchanges, credential boundaries, policy enforcement, and authorization decisions without exposing credentials. |
| Security architecture | Create sensitive-data and control overlays | arch-sensitive-data-overlays | Annotate data classification, encryption boundaries, key-management dependencies, audit paths, and security controls using explicit legends. |
| Embedded and real-time software design | Create hardware/software allocation views | arch-hw-sw-allocation-views | Map software services, drivers, firmware, and interfaces to processors, cores, devices, and execution environments while keeping software responsibilities central. |
| Embedded and real-time software design | Create task and interrupt interaction views | arch-task-interrupt-views | Show tasks, interrupt handlers, shared resources, interprocess communication, and priority relationships; identify assumptions about execution context. |
| Embedded and real-time software design | Create timing and lifecycle views | arch-timing-lifecycle-views | Depict startup, shutdown, periodic behavior, deadlines, and timing dependencies using supported timing or sequence notation; separate illustrative timing from measured timing. |
| Mermaid authoring and rendering | Author Mermaid flowcharts | arch-mermaid-flowcharts | Generate maintainable flowchart source with stable identifiers, subgraphs, labeled edges, and consistent styles; use explicit legends for custom architecture notation. |
| Mermaid authoring and rendering | Author Mermaid design diagrams | arch-mermaid-design-diagrams | Create sequence, class, state, and ER diagrams using syntax supported by the pinned Mermaid version and the intended Markdown host. |
| Mermaid authoring and rendering | Author Mermaid architecture views | arch-mermaid-architecture | Use native architecture or C4 syntax only after checking version support and stability; use clearly labeled flowchart-based architecture views when portability is more important. |
| Mermaid authoring and rendering | Render Mermaid locally and headlessly | arch-mermaid-rendering | Use the free/open-source Mermaid library and CLI to produce supported SVG, PNG, or PDF outputs; configure browser dependencies and fonts without requiring a hosted service. |
| Mermaid authoring and rendering | Diagnose Mermaid host compatibility | arch-mermaid-host-compatibility | Check parser errors, escaping, unsupported features, security settings, and renderer-version differences; validate in both the local renderer and target documentation host. |
| UMLet authoring and rendering | Author UMLet diagrams and maintain palettes | arch-umlet-authoring | Create and edit UML sketches with text-configured elements, palettes, and templates; review custom Java element code before compiling or executing it; retain native editable diagram source rather than only exported images. |
| UMLet authoring and rendering | Render UMLet diagrams | arch-umlet-rendering | Export diagrams to supported vector or raster formats using UMLet; automate batch rendering through an available UMLet command-line workflow or a self-hosted Kroki UMLet backend. |
| Other free/open-source authoring tools | Author and render PlantUML diagrams | arch-plantuml | Use PlantUML for supported UML structural and behavioral diagrams; render locally with required dependencies and retain the textual source. |
| Other free/open-source authoring tools | Author C4-PlantUML architecture views | arch-c4-plantuml | Use the free/open-source C4-PlantUML macros with PlantUML for consistent C4 views; pin and vendor macro dependencies for offline rendering. |
| Other free/open-source authoring tools | Author and render Graphviz diagrams | arch-graphviz | Use DOT graphs, clusters, attributes, and suitable Graphviz layout engines for dependency graphs, call graphs, and architecture topology views. |
| Other free/open-source authoring tools | Author and render D2 diagrams | arch-d2 | Create declarative architecture views with containers and labeled connections using the open-source D2 toolchain; select only free/open-source layout engines and extensions. |
| Other free/open-source authoring tools | Author and export diagrams.net diagrams | arch-diagrams-net | Use the open-source diagrams.net/draw.io editor for precise visual software design diagrams; retain editable native source and verify export readability. |
| Other free/open-source authoring tools | Create Excalidraw architecture sketches | arch-excalidraw | Use the open-source Excalidraw editor for exploratory architecture and design sketches; retain editable source and label informal notation explicitly. |
| Other free/open-source authoring tools | Create ArchiMate views with Archi | arch-archimate-archi | Use the open-source Archi application for application and technology architecture views with reusable model elements; keep views focused on software architecture concerns. |
| Rendering and execution infrastructure | Operate a self-hosted Kroki renderer | arch-kroki-renderer | Provide a local or self-hosted rendering gateway for supported languages such as Mermaid, PlantUML, Graphviz, D2, and UMLet; verify each backend and output format separately. |
| Rendering and execution infrastructure | Build reproducible rendering environments | arch-reproducible-rendering | Pin renderer versions, runtime dependencies, layout engines, fonts, and templates; document installation and invocation using only free/open-source components. |
| Rendering and execution infrastructure | Support offline and isolated rendering | arch-offline-rendering | Vendor includes, fonts, styles, and approved assets; disable unintended network access and avoid sending confidential architecture source to public rendering endpoints. |
| Rendering and execution infrastructure | Choose and verify export formats | arch-export-formats | Select SVG for scalable documentation, PNG for broad image compatibility, or PDF for print where supported; verify each selected backend rather than assuming universal support. |
| Rendering and execution infrastructure | Manage render failures and diagnostics | arch-render-diagnostics | Capture syntax errors, missing dependencies, timeouts, missing glyphs, and unsupported options; report failures accurately instead of presenting unverified output as successful. |
| Visual communication and layout | Apply semantic visual conventions | arch-visual-conventions | Define consistent shapes, line styles, arrow meanings, grouping, labels, and legends; distinguish data flow, control flow, dependency, and containment. |
| Visual communication and layout | Optimize layout and routing | arch-layout-routing | Reduce crossings and unnecessary bends, align related elements, preserve meaningful grouping, and tune automatic layouts without changing architectural meaning. |
| Visual communication and layout | Design accessible diagrams | arch-accessible-diagrams | Use readable typography, sufficient contrast, non-color-only distinctions, descriptive captions, and text alternatives appropriate to the output medium. |
| Visual communication and layout | Manage large diagrams with progressive detail | arch-large-diagrams | Split complex systems into linked views, apply intentional filters, and provide overview-to-detail navigation while maintaining shared identities. |
| Validation and architectural consistency | Validate syntax and rendering | arch-validate-syntax-rendering | Parse and render source with the selected tool and version; check that expected files exist and that outputs are nonempty and visually legible. |
| Validation and architectural consistency | Validate notation and relationship semantics | arch-validate-notation-semantics | Check notation rules, arrow direction, multiplicity, containment, state transitions, and legends; distinguish automated checks from manual review; review UMLet sketch fidelity. |
| Validation and architectural consistency | Validate consistency across views | arch-validate-cross-view | Reconcile names, responsibilities, interfaces, boundaries, and deployment mappings across structural, behavioral, data, and infrastructure diagrams. |
| Validation and architectural consistency | Validate diagrams against implementation evidence | arch-validate-implementation-evidence | Compare diagrams with supplied code, schemas, manifests, and configuration; record evidence locations and unresolved differences rather than silently reconciling them. |
| Validation and architectural consistency | Review assumptions and unsupported detail | arch-review-assumptions | Identify speculative components, inferred dependencies, stale elements, and missing evidence; label proposed designs separately from current-state diagrams. |
| Interoperability and reusable assets | Translate between diagram technologies | arch-translate-diagram-tech | Map equivalent concepts across Mermaid, PlantUML, UMLet, Graphviz, D2, and visual editors; maintain stable element identities independent of layout where practical; document unsupported constructs and avoid promising lossless round trips. |
| Interoperability and reusable assets | Build templates and style libraries | arch-templates-style-libs | Create reusable architecture, UML, data, and deployment templates with free/open-source renderers; define conventions, examples, and renderer compatibility. |
| Interoperability and reusable assets | Manage asset and dependency licensing | arch-asset-licensing | Check licenses for tools, layout engines, plugins, fonts, stencils, and icons separately; exclude assets whose terms conflict with the free/open-source-only requirement. |
| Documentation and lifecycle automation | Integrate diagrams into documentation | arch-diagram-docs-integration | Embed supported source blocks or rendered artifacts in Markdown and documentation builds; include captions, source links, and accessible alternatives. |
| Documentation and lifecycle automation | Version and review diagram source | arch-diagram-source-control | Store editable sources, configuration, and required assets in version control; review semantic changes separately from generated-image and layout noise. |
| Documentation and lifecycle automation | Automate rendering and regression checks | arch-render-automation | Run local or CI rendering with free/open-source tooling; fail on render errors and use appropriate structural or visual comparisons to detect unintended changes. |
| Documentation and lifecycle automation | Generate diagrams from verified technical inputs | arch-generate-from-inputs | Transform supplied schema definitions, dependency metadata, deployment manifests, or source analysis into diagrams; retain provenance and distinguish static dependencies from runtime interactions. |
| Documentation and lifecycle automation | Maintain current-state and future-state views | arch-current-future-state | Track diagram ownership, review status, architecture decisions, and migration stages; label current, proposed, transitional, and retired elements explicitly. |
