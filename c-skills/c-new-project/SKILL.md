---
name: c-new-project
description: Use when the user asks to create a new C project without narrowing scope. Orchestrates project foundation, build-system choice, layout, compiler flags, testing, CI, and documentation skills into a complete project, with profiles for hosted library, command-line tool, firmware, and kernel module. Not for a single concern (use the matching skill) or existing-project layout work (see c-project-setup).
---

# New C Project (Orchestrator)

## Scope
In: collecting inputs once, applying sub-skills in dependency order, verifying the
result, reporting.
Out (see sub-skills): all content detail — layout, build files, flags, test patterns,
CI config, docs structure — is owned by the skills listed below, not by this skill.

## Workflow
1. **Collect inputs once**: project name, profile (hosted library / command-line tool /
   firmware / kernel module), target platforms, C standard (default C17; C11 if the
   profile needs `threads.h` portability), license (ask once for libraries, omit for
   private applications), CI platform (default GitHub Actions). Infer what can be
   inferred; ask for the rest in a single round. Sub-skills must not re-ask inputs
   collected here.
2. **Apply skills in order** (tools and content are owned by each sub-skill; this list
   names skills only):
   1. c-project-setup — directory layout, pyproject-equivalent metadata, toolchain pin
   2. c-build-system-selection — Make vs CMake decision and skeleton
   3. c-code-organization — module boundaries, public headers, include discipline
   4. c-compiler-linker-usage — warning set (`-Wall -Wextra -Werror` baseline),
      sanitizer and optimization conventions
   5. c-unit-testing — test framework choice, first tests, coverage hook
   6. c-ci-cd — pipeline that runs build + tests + sanitizers + static analysis
   7. c-documentation — README, docstrings/comments convention, build-from-clone check
   Ordering rationale: warnings, tests, and layout precede CI so the pipeline only
   references things that already pass locally.
3. **Apply the profile overlay** (step 2 base is always built first):
   - hosted library: packaging/publishing per c-build-system-selection; API docs are
     mandatory in step 7.
   - command-line tool: usage/help/exit-code conventions come from the code-organization
     and documentation steps; add an integration smoke test in step 5.
   - firmware: hand off layout to c-embedded-project-setup (startup, linker script,
     host-buildable split); steps 5–6 run the host-side half.
   - kernel module: hand off to c-kernel-module-basics for module layout and the
     out-of-tree build; steps 5–6 use a VM-based test loop.
4. **Verify**: fresh clone → documented setup commands → build with `-Werror`, tests,
   and sanitizer run all pass → CI config matches the local commands exactly.
5. **Report** what was created, which profile was applied, and which optional steps were
   skipped.

## Profiles
- minimal: steps 1–2 only (throwaway prototype or single-file tool).
- standard: steps 1–4 + 5 (tests) — default for internal tools.
- full (default for "new project"): steps 1–5 with the profile overlay; for published
  libraries steps 6–7 are mandatory.

## Rules
- Never inline content owned by a sub-skill (flag lists, CMake snippets, CI YAML,
  test-framework incantations) in this skill or in the generated project beyond what
  the sub-skills prescribe.
- Inputs collected in step 1 are never re-asked by sub-skills.
- Never skip step 2.4 (warnings/sanitizers) even in minimal profiles — the flag set is
  the floor of the whole area.
- If a referenced sub-skill is not installed, perform its step from your own knowledge
  and flag the gap in the report.
- For a narrowed request ("just set up the tests", "fix my Makefile"), stop and route
  to the matching single skill instead of orchestrating.

## Done when
- A fresh clone completes setup with the documented commands: build with `-Werror`,
  tests, and a sanitizer run pass locally and in CI.
- The profile overlay is applied and named in the report (library / CLI / firmware /
  kernel module).
- Every generated artifact traces to a sub-skill step; nothing was invented ad hoc.
- The report lists skipped optional steps and any missing sub-skills.
