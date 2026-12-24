---
name: dotnet-sdk-cli-and-build
description: Use when building, testing, running, or publishing a .NET project with the SDK. Covers dotnet CLI workflows, SDK selection, target frameworks, restore, build, test, and publish. Not for repository layout and central package versions (see dotnet-solution-structure-central-packages).
---

# .NET SDK, CLI, and Build

## Scope
In: repeatable use of the .NET SDK and CLI for local development and CI.
Out (see other skills): repository layout, shared MSBuild configuration, and central package versions → dotnet-solution-structure-central-packages.

## Workflow
1. **Inspect the repository.** Find solution/project files, `global.json`, target frameworks, build scripts, and documented commands before choosing a command.
2. **Select the SDK intentionally.** Use the repository's `global.json` policy when present; check the selected SDK with `dotnet --info` and the installed SDK list.
3. **Restore before diagnosing build failures.** Use `dotnet restore` when needed; distinguish restore/package-source failures from compilation failures.
4. **Build the intended targets.** Run `dotnet build` for the solution or the narrowest relevant project. For multi-targeted projects, verify all declared target frameworks.
5. **Test the same configuration CI uses.** Run `dotnet test` with the repository's configuration and filters; do not treat a successful build as a passing test suite.
6. **Publish the deployable artifact.** Use `dotnet publish` for applications, select the intended configuration/runtime options, and verify the output rather than shipping build intermediates.

## Command selection
| Goal | Typical command | Check |
|---|---|---|
| Create a project from an installed template | `dotnet new <template>` | Inspect generated target framework and package references. |
| Restore dependencies | `dotnet restore` | Use the configured feeds and lock-file policy. |
| Compile | `dotnet build` | Use the same SDK, configuration, and targets as CI. |
| Run tests | `dotnet test` | Confirm the test project and filters were selected. |
| Run an app locally | `dotnet run --project <path>` | Confirm the startup project and environment. |
| Produce deployable files | `dotnet publish <project> -c Release` | Test the published output and target runtime. |

## SDK and target framework
- `global.json` selects an SDK according to its configured version and roll-forward policy; it does not set the application's target framework.
- The project TFM (for example, `net10.0`) determines the target API surface; the compiler language version is a separate setting.
- Do not force `LangVersion` to an unsupported value. Align language features with the installed SDK, TFM, and library compatibility requirements.
- Prefer repository-local .NET tools in a tool manifest when a tool must be reproducible across contributors and CI.
- Use `dotnet --list-sdks`, `dotnet --list-runtimes`, and `dotnet --info` to diagnose SDK/runtime selection before changing machine configuration.

## CI and diagnostics
- Build Release configuration in CI unless the project deliberately specifies another contract.
- Keep restore, build, test, and publish stages distinguishable so failures are attributable.
- Preserve test results and logs as CI artifacts when they help diagnose failures.
- For MSBuild problems, inspect evaluated properties and a binary log before changing shared build configuration.
- Avoid machine-specific paths and undocumented global tool dependencies.

## Rules
- Never infer the selected SDK only from the `TargetFramework` value.
- Never publish an application from Debug output as a substitute for the publish workflow.
- Never skip tests silently because a project or target was omitted from the command.
- Do not edit project settings to fix an environment mismatch until SDK selection and repository policy are understood.
- Use the existing repository command where one is documented; avoid inventing a competing build path.

## Done when
- The selected SDK and project targets are known.
- Restore, build, and relevant tests succeed with the repository's intended configuration.
- Published output exists for the intended deployment target and is verified.
- The commands and any required local tools are reproducible in CI.

## Sources
- [.NET CLI overview](https://learn.microsoft.com/en-us/dotnet/core/tools/)
- [`global.json` overview](https://learn.microsoft.com/en-us/dotnet/core/tools/global-json)
- [MSBuild command-line reference](https://learn.microsoft.com/en-us/visualstudio/msbuild/msbuild-command-line-reference)
- The CLI overview links to command-specific build and publish references.

Last verified: .NET SDK 10, 2026-12-23.
