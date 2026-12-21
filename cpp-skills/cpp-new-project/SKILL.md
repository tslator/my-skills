---
name: cpp-new-project
description: Use when the user asks to create a new general-purpose C++ project without narrowing scope. Orchestrates project foundation, toolchain, build system, dependencies, quality, testing, CI, and documentation into a coherent set of shared project decisions. Not for embedded targets (see cpp-new-embedded-project), Linux services (see cpp-new-linux-project), layout work on existing projects (see cpp-project-setup).
Depends-on: cpp-project-setup; cpp-cmake; cpp-code-organization; cpp-unit-testing; cpp-ci-cd; cpp-documentation
---

<!-- skill-type: orchestrator -->

# New C++ Project (Orchestrator)

## Scope
In: collecting inputs once, applying sub-skills in dependency order, applying one
profile overlay, verifying the result, reporting which skill owns each decision.
Out (see sub-skills): all content detail — layout, CMake files, compiler flags,
dependency manifests, test patterns, static-analysis config, CI YAML, docs
structure — is owned by the sub-skills below, never by this skill.

## Workflow
1. **Collect inputs once**: project name; profile (hosted library / command-line
   tool / application); target platforms; C++ standard; compiler baseline (oldest
   compiler version each required platform must support); license (ask once for
   libraries, omit for private applications); CI platform (default GitHub Actions).
   Infer what can be inferred from the request; ask for the rest in a single round.
   - Standard selection rule: pick the newest C++ standard supported by every
     compiler in the baseline matrix (cross-check against the toolchain matrix from
     cpp-toolchain-management); when the baseline is unknown, default to the newest
     standard all named platforms ship in their current LTS/distro versions rather
     than the newest standard overall.
   - Sub-skills must not re-ask inputs collected here.
2. **Apply base sub-skills in order** (each owns its own tools and content):
   1. cpp-project-setup — directory layout, standard and compiler baseline recorded,
      warning/warning-error baseline, documented build commands
   2. cpp-toolchain-management — compiler/standard-library matrix behind the step-1
      baseline, toolchain declaration files, developer parity
   3. cpp-cmake — target-based CMakeLists and CMake presets from day one (configure,
      build, test presets so local and CI commands are identical)
   4. cpp-dependency-management — Conan vs vcpkg vs FetchContent decision for the
      project's third-party needs, pinned versions
   5. cpp-code-organization — namespaces, header/source split, include discipline
   6. cpp-compiler-linker-usage — warning coverage and -Werror policy, optimization
      and sanitizer build conventions on top of the step-1 baseline
   7. cpp-unit-testing + cpp-test-frameworks — framework selection wired into CTest,
      then first tests against the public surface
   8. cpp-formatting-and-static-analysis — clang-format/clang-tidy gates over the
      layout and warning policy already fixed
   9. cpp-ci-cd — pipeline running configure, build, tests, static analysis with the
      recorded toolchain matrix
   10. cpp-documentation — README with the verified build commands, doc-comment
       convention, architecture notes
   Ordering rationale: the standard/compiler baseline must exist before CMake and
   flags can encode it; warnings are settled before tests so test code is held to the
   same gate; tests and static analysis exist before CI so the pipeline only
   automates things that already pass locally; docs come last so build instructions
   describe the verified state.
3. **Apply exactly one profile overlay** (the base remains required):
   - hosted library: cpp-libraries-and-packaging (static/shared choice, export and
     package config) plus cpp-api-and-library-design (public surface, error contract,
     compatibility boundary); API documentation is mandatory in step 10.
   - command-line tool: exit-code and failure conventions come from cpp-error-handling
     (exceptions vs error codes vs expected, and how failures reach the exit status);
     add an end-to-end invocation smoke check in step 7.
   - application: cpp-error-handling for the failure contract; add
     cpp-integration-testing when the application composes multiple components.
   - Add cpp-cross-compilation whenever a required target differs from the dev host:
     its sysroot and toolchain-file decisions feed back into steps 2 and 3 before CI
     is written.
4. **Verify**: clean clone → documented setup commands → configure via presets →
   build with warnings-as-errors → tests → static-analysis gate → docs build where
   generated. CI commands must match the local runnable set. If a platform in the
   matrix cannot run a gate locally, record it as CI-only with the reason.
5. **Report** the shared decisions (standard, compiler baseline, build system,
   framework, CI platform), the profile applied, and which sub-skill owns each.

## Shared decisions
Each collected input is recorded once and consumed by every skill that needs it:

| Input | Consumed by |
|---|---|
| profile | overlay selection; packaging and docs depth in steps 3 and 10 |
| target platforms | cpp-toolchain-management, cpp-cmake, cpp-ci-cd, cpp-cross-compilation |
| C++ standard | cpp-project-setup, cpp-cmake, cpp-code-organization, cpp-modern-practices |
| compiler baseline | cpp-toolchain-management, cpp-compiler-linker-usage, cpp-ci-cd |
| license | cpp-dependency-management, cpp-libraries-and-packaging, cpp-documentation |
| CI platform | cpp-ci-cd, cpp-formatting-and-static-analysis, cpp-code-coverage |

## Anti-duplication
- Each decision appears in exactly one owning skill's output; other skills reference
  it, never restate it. If two sub-skills would both pick a value (e.g. the test
  framework), the earlier step's choice binds the later one.
- If a sub-skill is unavailable, stop at that ownership boundary and report the
  blocked handoff instead of inventing its content.

## Rules
- Never duplicate sub-skill content (flag lists, CMake snippets, CI YAML, framework
  incantations) in this skill or in the generated project beyond what the sub-skills
  prescribe.
- Inputs collected in step 1 are never re-asked by sub-skills.
- Prefer one standard/compiler decision recorded once and referenced everywhere;
  never let per-file or per-target settings silently diverge from it.
- Do not call an unavailable platform gate passing; mark it CI-only or not
  applicable with the technical reason.

## Done when
- A clean clone configures and builds using the recorded presets and documented
  commands, with warnings-as-errors clean on the baseline toolchain.
- Tests pass locally and the CI pipeline defines build + test + static-analysis
  stages for the recorded platform matrix.
- The profile overlay is applied and named in the report (library / CLI tool /
  application, plus cross-compilation if applicable).
- README build instructions were executed verbatim from the clean clone and worked.
- Every generated artifact traces to a sub-skill step; the report lists each shared
  decision and its owning skill.
