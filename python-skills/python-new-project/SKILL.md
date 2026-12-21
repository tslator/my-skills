---
name: python-new-project
description: Use when the user asks to create a new Python project without narrowing scope. Orchestrates project setup, dependencies, quality, typing, testing, CI, and docs into a profile-selected complete project. Not for layout/environment work on an existing project (see python-project-setup).
---

<!-- skill-type: orchestrator -->

# Python New Project (Orchestrator)

## Scope
In: collecting inputs once, applying sub-skills in dependency order, verifying the result, reporting.
Out (see sub-skills): all content detail — layout, tool choices, configs, test patterns — is owned by the skills listed below, not by this skill.

## Workflow
1. **Collect inputs once**: project type, name, Python version, host/CI platform, license. Infer what can be inferred; ask for the rest in a single round.
   - Defaults when unanswered: Python version → python-project-setup's version rule; CI platform → GitHub Actions; license → ask once for libraries, omit for private applications.
   - Sub-skills must not re-ask inputs collected here.
2. **Select a profile** from the table below. A handoff is **required** when the
   profile names it, **optional** only when its condition is true, and **routing**
   when the request belongs to one narrowed owner.
3. **Apply selected skills in order** (tools are owned by each skill):
   1. python-project-setup
   2. python-dependency-management
   3. python-code-quality
   4. python-type-annotations
   5. python-unit-testing
   6. python-ci-cd
   7. python-documentation
   8. python-logging-and-observability (optional, for a long-running service)
   Ordering rationale: quality, typing, and testing precede CI so the pipeline only references tools that exist locally and already pass.
4. **Verify only the selected profile's gates**: run the documented setup command;
   run each configured lint, type-check, and test command owned by that profile;
   validate CI only when python-ci-cd is required. Excluded capabilities are not
   applicable; do not invent a gate for them.
5. **Report** created artifacts, optional outcomes, unavailable skills, and any gate
   that cannot run with its reason.

## Profiles
| Profile | Required skills and gates | Optional skills |
|---|---|---|
| `minimal` | python-project-setup, python-dependency-management; setup succeeds | python-code-quality for a maintainable script rather than a throwaway |
| `standard` | minimal plus python-code-quality, python-type-annotations, python-unit-testing; configured lint/type/test commands pass | python-ci-cd, python-documentation |
| `full` (default) | all standard skills plus python-ci-cd and python-documentation; local commands and CI agree | python-logging-and-observability for a service |

Routing: existing-project environment work goes to python-project-setup. A narrowed
request goes directly to the owner of the requested concern. A missing selected
skill blocks at that boundary; the orchestrator does not inline the owner's work.

## Failure modes
- **Profile inflation:** choosing `full` for a throwaway script adds CI and docs gates nobody will maintain. Choose the smallest profile whose gates match the project's expected lifetime.
- **Gate drift:** CI references a tool that is not in the local gate, so CI and local results disagree. The Done-when check catches this only if both are run.
- **Re-asking:** a sub-skill prompts again for the Python version or license. Inputs from step 1 are the single source; a re-ask means step 1 was incomplete.
- **Silent skip:** an optional skill is dropped without a report line. Every skipped skill must appear in the report with its reason.

## Rules
- Never inline content owned by a sub-skill (tool names, config snippets, command flags) in this skill or in the generated project beyond what the sub-skills prescribe.
- Inputs collected in step 1 are never re-asked by sub-skills.
- If a required or selected-optional skill is unavailable, stop at that ownership
  boundary, report the blocked handoff, and continue only independent work.

## Done when
- A fresh clone completes setup with the documented commands.
- Every gate required by the selected profile passes; excluded gates are explicitly
  reported as not applicable rather than invented.
- CI, when selected, references only tools actually configured in the project.
- The report names the profile, every created artifact, every optional outcome, and
  any blocked handoff.
