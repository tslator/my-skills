---
name: python-new-project
description: Use when the user asks to create a new Python project without narrowing scope. Orchestrates python-project-setup, python-dependency-management, python-code-quality, python-type-annotations, python-unit-testing, python-ci-cd, and python-documentation into a complete project. Not for a single concern (use the matching individual skill) or for layout/environment work on an existing project (see python-project-setup).
---

# Python New Project (Orchestrator)

## Scope
In: collecting inputs once, applying sub-skills in dependency order, verifying the result, reporting.
Out (see sub-skills): all content detail — layout, tool choices, configs, test patterns — is owned by the skills listed below, not by this skill.

## Workflow
1. **Collect inputs once**: project type, name, Python version, host/CI platform, license. Infer what can be inferred; ask for the rest in a single round.
   - Defaults when unanswered: Python version → python-project-setup's version rule; CI platform → GitHub Actions; license → ask once for libraries, omit for private applications.
   - Sub-skills must not re-ask inputs collected here.
2. **Apply skills in order** (tools are owned by each sub-skill; this list names skills only):
   1. python-project-setup
   2. python-dependency-management
   3. python-code-quality
   4. python-type-annotations
   5. python-unit-testing
   6. python-ci-cd
   7. python-documentation
   8. python-logging-and-observability (optional, by project type)
   Ordering rationale: quality, typing, and testing precede CI so the pipeline only references tools that exist locally and already pass.
3. **Verify**: fresh clone → documented setup commands → lint, type-check, and tests pass → CI config validates against the installed tools.
4. **Report** what was created and which optional skills were skipped.

## Profiles
- minimal: steps 1–2 only (script/prototype: step 1 alone is acceptable, inline script metadata allowed).
- standard: steps 1–5.
- full (default for "new project"): steps 1–7; add step 8 for services; for libraries steps 6–7 are mandatory and step 8 is optional.

## Rules
- Never inline content owned by a sub-skill (tool names, config snippets, command flags) in this skill or in the generated project beyond what the sub-skills prescribe.
- Inputs collected in step 1 are never re-asked by sub-skills.
- If a referenced sub-skill is not installed, perform its step from your own knowledge and flag the gap in the report.

## Done when
- A fresh clone completes setup with the documented commands, and lint, type-check, and tests pass.
- CI config exists and references only tools actually configured in the project.
- The report lists every created artifact and every skipped optional skill with its reason.
