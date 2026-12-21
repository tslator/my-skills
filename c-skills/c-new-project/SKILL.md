---
name: c-new-project
description: Use when the user asks to create a new C project without narrowing scope. Orchestrates project foundation, build-system choice, layout, compiler flags, testing, CI, and documentation with profiles for hosted library, command-line tool, firmware, and kernel module. Not for existing-project layout work (see c-project-setup).
---

<!-- skill-type: orchestrator -->

# New C Project (Orchestrator)

## Scope
In: collecting inputs once, applying sub-skills in dependency order, verifying the
result, reporting.
Out (see sub-skills): all content detail — layout, build files, flags, test patterns,
CI config, docs structure — is owned by the skills listed below, not by this skill.

## Workflow
1. **Collect inputs once**: project name, profile (hosted library / command-line tool /
   firmware / kernel module), target platforms, C standard (default C17 only when every
   target toolchain supports it; otherwise select the newest standard or language
   feature set supported by every required compiler and standard library), license
   (ask once for libraries, omit for
   private applications), CI platform (default GitHub Actions). Infer what can be
   inferred; ask for the rest in a single round. Sub-skills must not re-ask inputs
   collected here.
2. **Apply required base skills in order** (tools and content are owned by each
   sub-skill):
   1. c-project-setup — directory layout, CMake/Make metadata, toolchain pin
   2. c-build-system-selection — Make vs CMake decision and skeleton
   3. c-code-organization — module boundaries, public headers, include discipline
   4. c-compiler-linker-usage — warning set (`-Wall -Wextra -Werror` baseline),
      sanitizer and optimization conventions
   5. c-unit-testing — test framework choice, first tests, coverage hook
   6. c-ci-cd — pipeline that runs build + tests + sanitizers + static analysis
   7. c-documentation — README, docstrings/comments convention, build-from-clone check
   Ordering rationale: warnings, tests, and layout precede CI so the pipeline only
   references things that already pass locally.
3. **Apply exactly one profile overlay** (the base remains required):
   - hosted library: packaging/publishing per c-build-system-selection; API docs are
     mandatory in step 7.
   - command-line tool: usage/help/exit-code conventions come from the code-organization
     and documentation steps; add an integration smoke test in step 5.
   - firmware: hand off layout to c-embedded-project-setup (startup, linker script,
     host-buildable split); steps 5–6 run the host-side half.
   - kernel module: hand off to c-kernel-module-basics for module layout and the
     out-of-tree build; steps 5–6 use a VM-based test loop.
4. **Verify applicable base and overlay gates**: fresh clone → documented setup
   commands → build with the selected warning policy → tests → sanitizer run where
   the target supports it → CI commands matching the local runnable set. Firmware
   and kernel profiles verify their host-testable portion locally and the target
   behavior with the environment named by the overlay. If a target cannot run a
   sanitizer or VM-only test, record the gate as not applicable with the technical
   reason and the verification substituted for it.
5. **Report** the profile, completed skills, unavailable gates, and blocked handoffs.

## Profiles
- **hosted library**: all seven base skills; packaging via c-build-system-selection
  and API documentation via c-documentation are required.
- **command-line tool**: all seven base skills; help/exit behavior from
  c-code-organization and an integration smoke test from c-unit-testing are required.
- **firmware**: all seven base skills in their host-testable form plus
  c-embedded-project-setup (required overlay) for startup, linker, and hardware
  boundaries.
- **kernel module**: applicable base skills plus c-kernel-module-basics (required
  overlay) for out-of-tree layout; build/test use its VM loop instead of a hosted
  executable loop.

Every base handoff is required for the selected profile. Overlay skills are required
only for the matching project profile. A narrowed existing-project layout request is
routing to c-project-setup; build selection and test-only requests route to
c-build-system-selection and c-unit-testing.

## Rules
- Never inline content owned by a sub-skill (flag lists, CMake snippets, CI YAML,
  test-framework incantations) in this skill or in the generated project beyond what
  the sub-skills prescribe.
- Inputs collected in step 1 are never re-asked by sub-skills.
- Do not call an unavailable target capability passing. Mark it not applicable only
  with a toolchain/target reason and the alternate verification.
- If a base or selected overlay skill is unavailable, stop at that ownership
  boundary and report the blocked handoff instead of inventing its content.

## Done when
- A fresh clone completes setup and all gates applicable to the selected profile.
- The profile overlay is applied and named in the report (library / CLI / firmware /
  kernel module).
- Every generated artifact traces to a sub-skill step; nothing was invented ad hoc.
- The report lists required skills, unavailable gates, and blocked handoffs.
