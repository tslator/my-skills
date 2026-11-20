# Ontology for PRD-Driven Development Skill Selection

## Purpose of this document

Use this document as a discussion brief with an AI agent to explore how an ontology could improve an existing development skill collection and its administrative selection skill.

This is a design discussion, not a request to build or activate an agent. All proposed concepts, relationships, and implementation choices below are candidates for evaluation, not descriptions of an existing implementation.

## 1. Existing context

The following context has been established:

- I have a collection of development skills covering areas such as project setup, technology stacks, and coding.
- One skill is an **admin skill**.
- The admin skill is intended to analyze a project's product requirements document (PRD), determine which skills are relevant to the application, and enable those skills for development.
- I want to understand whether an ontology would help, how it would apply, and how to describe, define, and implement it.

The following details have **not** been established:

- The current skill file format or directory layout.
- The mechanism by which skills are enabled or disabled.
- The number and granularity of existing skills.
- Whether skills already contain structured metadata.
- The execution environment and agent platform.
- Existing rules for technology selection, dependencies, conflicts, or human approval.

Do not invent these details. Ask for representative examples before proposing changes that depend on them.

## 2. Central design question

**How should the admin skill connect requirements expressed in a PRD to an appropriate, explainable set of enabled development skills?**

A useful conceptual distinction is:

| Element | Responsibility |
|---|---|
| Skill collection | Holds the instructions or capabilities available for development. |
| Ontology | Defines shared concepts and the meanings of relationships among them. |
| Skill metadata | Describes particular skills using those concepts and relationships. |
| Selection policy | Specifies how requirements, constraints, dependencies, and uncertainty affect selection. |
| Admin skill | Interprets the PRD and applies the descriptions and policy to select skills. |
| Enablement mechanism | Makes the approved skills available to the development process. |

An ontology is not, by itself, a selector, dependency resolver, or activation system. Those mechanisms use the ontology and its associated data.

## 3. What an ontology would contribute

A flat collection may contain names and descriptions. An ontology adds explicit meanings and relationships that can support questions such as:

- Which skills provide a capability required by the PRD?
- Which skills apply to a technology explicitly required by the project?
- Which additional skills are mandatory dependencies?
- Which skills are recommendations rather than requirements?
- Which candidate skills are alternatives rather than complementary choices?
- Which requirements remain uncovered by the collection?
- Why was a particular skill selected, excluded, or deferred?

The goal is not to add formalism for its own sake. The ontology should improve selection accuracy, consistency, maintenance, or explanation.

## 4. Candidate concepts

Start small and test these concepts against actual skills and PRDs.

| Concept | Proposed meaning |
|---|---|
| Skill | An identifiable unit of development guidance that can be selected and enabled. |
| Capability | An outcome or type of work that a skill supports. |
| Requirement | A project need extracted from the PRD, with supporting text. |
| Technology | A language, framework, platform, tool, database, or other technical component. |
| Practice | A development approach, such as automated testing or security review. |
| Constraint | A restriction on acceptable solutions or selections. |
| Project context | Information about the project that affects applicability. |

Keep capabilities distinct from technologies. For example, relational persistence is a capability; a particular database is a technology choice. A PRD can require the former without specifying the latter.

Also distinguish reusable concepts from project-specific observations. A capability can be shared across projects; a particular requirement and its PRD evidence belong to a specific project analysis.

## 5. Candidate relationships

These are proposed meanings, not existing field names or an implementation schema.

| Relationship | Proposed meaning |
|---|---|
| Skill provides capability | The skill supports performing a defined kind of work. |
| Skill applies to technology | The skill is relevant when that technology is in use. |
| Skill requires skill | Selecting the first skill mandates inclusion of the second, subject to policy and conflict checks. |
| Skill recommends skill | The second skill is useful but not mandatory. |
| Skill conflicts with skill | The two skills cannot be jointly selected under specified conditions. |
| Skill is alternative to skill | The skills may satisfy the same need through different approaches. |
| Requirement calls for capability | The requirement creates a need for the capability. |
| Requirement constrains technology | The requirement mandates, permits, or excludes a technology choice. |

Define the direction and scope of each relationship. In particular:

- A recommendation must not silently become a hard dependency.
- Alternative skills are not necessarily incompatible.
- A conflict may be conditional rather than universal.
- Applicability to a technology does not imply that the technology is required.
- A relationship should not be treated as transitive unless its definition warrants that behavior.

## 6. Illustrative selection example

Assume, only for illustration, that a PRD says:

> Build a service with an HTTP API, relational data storage, and automated tests.

The admin skill could identify:

| PRD evidence | Interpreted need | Candidate skill category |
|---|---|---|
| HTTP API | Implement an HTTP API | API development |
| Relational data storage | Implement relational persistence | Relational database development |
| Automated tests | Develop automated tests | Automated testing |

This text does not specify a programming language, web framework, database product, or hosting provider. The selector should not present any such choice as an explicit PRD requirement.

If every available database skill is product-specific, the analysis should report a technology decision to resolve rather than silently enable all of them or choose one without explanation.

## 7. Proposed reasoning process

This is a candidate process for discussion, not a description of the current implementation.

1. **Read the PRD and project context.** Preserve the relevant evidence and note missing information.
2. **Extract requirements and constraints.** Separate explicit statements from interpretations and optional suggestions.
3. **Map requirements to shared concepts.** Normalize aliases and match the language to capabilities, technologies, and practices.
4. **Find candidate skills.** Use structured relationships and, where helpful, semantic matching.
5. **Evaluate applicability.** Check technologies, project context, and conditional requirements.
6. **Resolve dependencies and alternatives.** Detect cycles, conflicts, and unresolved choices.
7. **Check coverage.** Identify requirements for which no suitable skill exists.
8. **Produce a selection proposal.** Explain inclusions, exclusions, recommendations, and open decisions.
9. **Apply the enablement policy.** Enable only selections that satisfy the agreed approval and validation rules.

Interpretation and enablement should remain distinguishable so that a questionable interpretation does not automatically cause activation.

## 8. Implementation techniques to evaluate

### A. Controlled vocabulary and taxonomy

Establish canonical concept names, definitions, aliases, and broader/narrower categories.

This can reduce inconsistent naming, but a category hierarchy alone does not express all the dependencies and selection relationships needed here.

### B. Structured metadata

Represent skill descriptions and links in a machine-readable format such as YAML or JSON. Define a schema and validate the records.

The actual field names should be designed after reviewing the current skill format. A structured registry can implement a lightweight ontology without requiring a dedicated graph database.

### C. Explicit rules and dependency resolution

Use rules for mandatory dependencies, conditional applicability, exclusions, and approval requirements. Define how contradictory rules are handled.

Some selection constraints belong in operational policy rather than in the ontology itself. Keep that boundary explicit.

### D. LLM or embedding-based semantic matching

Use language understanding to map varied PRD wording to known concepts and candidate skills.

Treat these mappings as proposals that can be checked against evidence and rules. Semantic similarity alone does not establish a hard dependency or justify a technology choice. Do not present confidence scores as calibrated probabilities unless they have been evaluated as such.

### E. Graph representation and formal standards

Consider these only if the expected benefits justify the complexity:

- **RDF:** represents facts as subject–predicate–object statements.
- **RDFS:** provides basic vocabulary for classes and properties.
- **OWL:** provides richer formal ontology definitions and logical reasoning.
- **SKOS:** supports controlled vocabularies, labels, and broader/narrower concepts.
- **SHACL:** validates RDF data against specified shapes and constraints.
- **SPARQL:** queries RDF graphs.

A graph representation and a formal ontology are related but not identical. A graph database is not required to begin.

If considering OWL, discuss its open-world semantics: a missing assertion is not automatically false. A selector may need a separate completeness policy to decide what an absent capability or dependency declaration means.

## 9. Expected selection report

Discuss an output contract that records:

- The PRD requirement and supporting excerpt.
- Whether the interpretation is explicit, inferred, or unresolved.
- The capability or constraint identified.
- Candidate and selected skills.
- Reasons for inclusion or exclusion.
- Dependencies added and the reason for each addition.
- Conflicts and alternative implementations.
- Uncovered requirements.
- Decisions that require approval or clarification.
- The skill registry and policy versions used, if versioning is adopted.

Prefer an auditable explanation over a bare list of enabled skills.

## 10. Validation and evaluation

Evaluate the approach on representative PRDs and skill records before expanding the ontology.

Useful test cases include:

- A requirement that directly matches an existing capability.
- A requirement expressed through unfamiliar wording or an alias.
- A capability requirement without a specified technology.
- Multiple alternative skills that satisfy the same need.
- A mandatory dependency chain.
- A dependency cycle or contradictory selection constraints.
- A conditionally applicable skill.
- A requirement with no supporting skill.
- Missing or inconsistent metadata.
- An ambiguous PRD that should trigger clarification rather than activation.

Review incorrect inclusions, missed skills, unsupported technology choices, unresolved conflicts, and the quality of explanations. Distinguish metadata validation from evaluation of the admin skill's interpretation and selection behavior.

## 11. Questions for the AI agent

1. What decisions does the admin skill need to make, and which are currently unreliable?
2. Which concepts are necessary to support those decisions, and which would add unnecessary complexity?
3. How should capabilities be distinguished from technologies, practices, and individual skills?
4. Which relationship meanings need formal definitions?
5. What information already exists in the skill files, and what metadata is missing?
6. How should explicit PRD requirements be distinguished from inferred needs and recommended practices?
7. Which decisions should be deterministic, and where is semantic interpretation appropriate?
8. How should dependencies, alternatives, conditional applicability, and conflicts be represented?
9. When should the system ask for clarification instead of enabling a skill?
10. Is a lightweight registry sufficient, or is there a demonstrated need for RDF, OWL, or graph infrastructure?
11. How should the ontology, metadata, and selection policy be versioned and maintained?
12. How will the design be tested against real PRDs and expected selections?

## 12. Suggested starting position

Begin with a controlled vocabulary, structured skill metadata, explicit selection rules, and an evidence-based selection report. Use semantic matching to interpret PRD language, but check its outputs against the registry and policy.

Expand to formal ontology tooling only when actual use cases expose a need that the simpler approach does not meet.

## 13. Discussion request to give the AI agent

Please help me evaluate this design against my actual skill collection and admin skill. Start by distinguishing what is already implemented from what this document proposes. Request representative skill definitions, the current admin skill instructions, a sample PRD, and an explanation of how enablement works before recommending implementation-specific changes.

Then propose the smallest useful concept model, relationship definitions, metadata representation, selection policy, and evaluation plan. Explicitly identify assumptions and tradeoffs. Do not assume I need a graph database or formal ontology language. Do not implement or activate anything unless I ask you to proceed.
