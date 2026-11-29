# Skill Library Quality Improvement Plan

Status: implemented 2026-11-29. Source: repository-wide skill content review.

## Goal

Harden the library's semantic quality without changing its agent-harness
compatibility model. The work focuses on accurate guidance, clear skill
ownership, consistent inter-skill relations, coherent orchestrator profiles,
and reliable completion criteria.

## Non-goals

- Expanding the catalog with new subject areas.
- Redesigning OpenCode, Copilot, Claude, or other agent harness integration.
- Reworking the installer solely for presentation or discoverability.
- Changing command syntax unless a skill/content issue requires it.
- Treating adjacent-skill references as automatic installation prerequisites.

## Baseline findings

The review covered 230 ready skills across six subject areas. Structural
validation passes: every taxonomy row resolves, required sections are present,
the dependency graph is acyclic, and all commands validate.

The principal issues are:

1. Orchestrator workflows and taxonomy `Depends-on` metadata do not agree.
2. Several isolated instructions are technically wrong or unsafe.
3. Some routing clauses use generic phrases instead of exact owning slugs.
4. Profile scopes and completion gates conflict in multiple orchestrators.
5. Fleet state transitions do not consistently define commit, close, abort,
   claim, and cleanup behavior.
6. Engineering-brief lifecycle rules do not cover constraint IDs completely.
7. Some recommendations are categorical where conditional decision rules
   would be more accurate.

## Content contracts to establish

### Relationship model

Use four distinct relation types consistently:

- **Required dependency**: the parent skill is incomplete or misleading
  without the dependency. These belong in taxonomy `Depends-on`.
- **Optional profile dependency**: a skill used only for a specific project
  profile. The orchestrator must name the profile and condition explicitly.
- **Routing reference**: the current skill does not own the concern. Use the
  exact owning slug in `Not for ... (see <slug>)` and Scope Out.
- **Runtime prerequisite**: external commands, services, or credentials
  required to run a workflow. Document these in the skill, not as taxonomy
  dependencies unless an actual skill slug is required.

### Description and scope contract

- Every `Not for` clause names an exact skill slug.
- If no owner exists, state that the concern is outside the library's scope;
  do not use “the matching skill” or equivalent.
- Descriptions, taxonomy briefs, Scope Out, and workflow handoffs must use
  the same owner for the same concern.
- `Depends-on` remains reserved for true prerequisites.

### Orchestrator contract

Every orchestrator must define:

- Profiles and their exact included skills.
- Required versus optional profile dependencies.
- Required quality gates for each profile.
- Inputs collected once and never re-asked.
- Behavior when the project has no applicable test, lint, or build command.
- A completion contract no stronger or broader than the selected profile.

## Workstreams

### 1. Correct high-impact technical guidance

Fix or replace the following instructions:

- Make MicroPython flash erasure opt-in and recovery-only; require board and
  target confirmation, current firmware documentation, and a backup check.
- Correct the SSRF rule to validate redirects and the address used for the
  actual connection, accounting for DNS rebinding risk.
- Correct the Uvicorn invocation and validate the documented command shape.
- Separate the strict production CSP target from a clearly labeled temporary
  compatibility posture; prefer hashes/nonces over `'unsafe-inline'`.
- Explain the actual htmx live-region requirement and require assistive
  technology or accessibility verification.
- Replace the C11/compiler cutoff rationale with a target/toolchain support
  rule.
- Remove Python-specific “pyproject-equivalent” language from `c-new-project`.

Acceptance criteria:

- Every cited command is syntactically valid in its stated context.
- Destructive operations have explicit preconditions and recovery guidance.
- Security guidance does not imply that a single check provides stronger
  protection than it actually provides.
- C and Python examples remain domain-appropriate.
- The repository skill validator passes.

### 2. Repair orchestrator profiles and dependencies

Audit and align:

- `python-new-project`
- `web-new-project`
- `c-new-project`
- `arch-diagram-workflow`

For each orchestrator:

1. Enumerate the skills in every profile.
2. Distinguish required and optional dependencies.
3. Align taxonomy `Depends-on` with the relationship contract.
4. Remove ambiguous step-number profile references.
5. Align Done when, Rules, and verification with the selected profile.
6. Define missing-skill and missing-quality-gate behavior without silently
   inlining work owned by another skill.

Architecture-specific work must also ensure its planning, notation, tool,
rendering, validation, licensing, export, and documentation handoffs are
represented consistently.

Acceptance criteria:

- Every workflow handoff is classified as required, optional, or routing.
- No profile promises less work than mandatory rules or Done when requires.
- Taxonomy metadata and skill frontmatter do not contradict each other.
- Dependency closure contains only true or documented profile prerequisites.

### 3. Make ownership routing explicit

Perform a cross-library audit of descriptions, Scope Out sections, and
taxonomy briefs. Replace generic routing such as:

- “the matching skill”
- “the matching notation skill”
- “the matching tool skill”
- a template or command as an ownership target

with exact owning slugs. Prioritize architecture skills because of catalog
size and adjacency density, then C, Python, Web, Meta, and Fleet.

For concerns without an owner:

- Remove the routing clause if the concern belongs in the current skill.
- Name the exclusion as outside the library.
- Create a proposal for a new owner only when the concern is substantial and
  will recur; do not create one solely to satisfy wording.

Acceptance criteria:

- No generic owner phrase remains in frontmatter `Not for` clauses.
- Every parenthetical `see` reference names an existing slug in the same area.
- Descriptions, taxonomy briefs, and Scope Out use the same owner.

### 4. Replace absolute rules with decision criteria

Review categorical guidance in realtime, styling, testing, and project setup.
At minimum, address:

- SSE versus polling and WebSocket selection.
- Event IDs versus lossless delivery guarantees.
- Chat and collaboration transport selection.
- Dark-mode counterpart requirements.
- Quality checks stated as universal when a project may not use the feature.

Use this writing pattern:

- state the default;
- state the condition under which the default changes;
- state the verification required;
- state a failure or unsupported case explicitly.

Acceptance criteria:

- Rules distinguish defaults from hard invariants.
- Tradeoffs are documented where multiple valid designs exist.
- Completion gates apply only to features and states present in the project.

### 5. Reconcile Fleet lifecycle semantics

Create one consistent lifecycle for:

- issue claimed;
- worker dispatched;
- worker blocked;
- implementation verified;
- commit required, optional, or deferred;
- issue closed;
- claim released on failure;
- worker/pane cleanup;
- partial batch integration.

Apply it consistently to:

- `fleet-orchestrator`
- `fleet-bead-pilot`
- worker prompt reference
- approval-gate templates

Rules must state the authoritative transition for stop, abort, approval
denial, implementation failure, commit failure, and partial batch success.

Acceptance criteria:

- Every exit path defines bead state, claim state, workspace state, and
  cleanup responsibility.
- A failed commit cannot leave an issue falsely represented as complete.
- No lifecycle step closes an issue twice.
- Conservative and explicitly commit-enabled modes are distinguishable.
- Partial batches identify which changes were integrated and which remain.

### 6. Complete engineering-brief lifecycle rules

Update the brief skill, template, reviewer, and audit checklist together:

- Apply ID permanence and delta behavior to `C-###` constraints.
- Include changed/new/removed constraints in changelog reconciliation.
- Define exactly where section-4 confirmed decisions cite RB-IDs.
- Ensure audit severity and re-audit behavior cover constraints.
- Clarify the owner or out-of-library status for skill authoring.

Acceptance criteria:

- Requirement and constraint IDs follow equally explicit lifecycle rules.
- A confirmed technology decision has one documented RB-ID location.
- Authoring, review, and audit artifacts agree on the same checks.
- Historical reports remain append-only and are not rewritten.

### 7. Strengthen semantic validation

Extend `scripts/check_skills.py` only after the human-readable contracts above
are settled. Add checks where machine-verifiable:

- `Not for` exclusions must not use known generic owner phrases.
- Every exact slug in a `Depends-on` field exists in the same area.
- Orchestrator descriptions identify adjacent non-orchestrator routing owners.
- Orchestrator profile/dependency references remain synchronized if represented
  in structured metadata.
- Known destructive command markers require nearby confirmation or recovery
  language, if this can be implemented without excessive false positives.

Add focused fixtures for validator behavior. Do not turn the validator into a
substitute for technical review.

Acceptance criteria:

- New checks catch the classes of regressions they claim to cover.
- Existing valid skills pass or have explicit, reviewed migrations.
- Failure messages identify the file and violated contract.
- False-positive-prone prose heuristics are documented or avoided.

## Execution order and dependencies

1. Correct high-impact technical guidance.
2. Establish the relationship and routing contract through orchestrator and
   ownership fixes.
3. Convert absolute rules and complete the profile cleanup.
4. Reconcile Fleet and Meta lifecycle rules.
5. Add semantic validator checks after content migrations.
6. Run final cross-library review and validation.

## Validation plan

Run after each workstream:

```bash
python3 scripts/check_skills.py
python3 scripts/check_commands.py
git diff --check
```

For the final integration:

- Run the full skill and command validators.
- Review all changed frontmatter and taxonomy briefs for routing consistency.
- Verify orchestrator dependency closure using the installer dry-run mode.
- Spot-check corrected commands in isolated fixtures where feasible.
- Inspect Fleet and Meta lifecycle examples for every exit path.
- Confirm no unrelated changes enter the work.

## Definition of done

- The identified high-impact technical errors are corrected.
- All orchestrator profiles, dependencies, workflows, and completion criteria
  agree.
- Routing uses exact owners or explicit out-of-scope language.
- Fleet has a single coherent lifecycle.
- Engineering briefs handle requirements and constraints symmetrically.
- Conditional guidance is expressed with defaults, exceptions, and verification.
- Automated validation protects the contracts that can be checked reliably.
- The full validator suite and final diff checks pass.
