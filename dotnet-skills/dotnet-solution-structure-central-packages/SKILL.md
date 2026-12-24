---
name: dotnet-solution-structure-central-packages
description: Use when setting up or standardizing a .NET repository's solution and project structure. Covers shared MSBuild properties, central package management, SDK pinning policy, and project references. Not for invoking SDK build and publish workflows (see dotnet-sdk-cli-and-build).
Depends-on: dotnet-sdk-cli-and-build
---

# .NET Solution Structure and Central Packages

## Scope
In: repository-level organization and shared project/package configuration.
Out (see other skills): running SDK build, test, and publish workflows → dotnet-sdk-cli-and-build.

## Workflow
1. **Map the current repository.** Identify applications, libraries, tests, deployable units, and existing solution/project references before restructuring.
2. **Choose the smallest useful layout.** Group by deployable or domain boundary; do not add projects only to imitate a template.
3. **Centralize stable shared settings.** Use root-level `Directory.Build.props` for properties genuinely shared by projects; use `Directory.Build.targets` for shared target logic only when necessary.
4. **Centralize package versions when useful.** Add `Directory.Packages.props` and enable Central Package Management for consistent version selection; keep each project's `PackageReference` explicit.
5. **Pin toolchain policy.** Use `global.json` where a repository needs predictable SDK selection; document its roll-forward and update policy.
6. **Verify the graph.** Build all projects and inspect references for cycles, accidental dependency direction, and package-version conflicts.

## Layout decisions
- A small application may need one project and one test project, not separate Domain, Application, Infrastructure, and API assemblies.
- Split projects when boundaries need independent reuse, ownership, deployment, or enforced dependency direction.
- Keep tests near the code in repository organization, while retaining test projects separate from production assemblies.
- Use a solution file to group projects and support common tooling; solution folders do not create architectural boundaries.
- Prefer explicit project references over implicit source inclusion across unrelated directories.

## Shared MSBuild files
- `Directory.Build.props` is imported early and can establish defaults such as nullable analysis, warnings, or common language settings.
- `Directory.Build.targets` is imported later and can add or extend build targets. Keep custom targets narrow and documented.
- MSBuild searches parent directories for these files; a nearer file can change which shared settings apply.
- Avoid hidden conditions that make local and CI builds differ without an explicit reason.
- Keep environment-specific values out of committed project defaults; inject them through the appropriate deployment configuration.

## Central Package Management
- Declare package versions once with `PackageVersion` in `Directory.Packages.props`; omit `Version` from matching `PackageReference` items.
- Keep package references in the project that uses them. Central versions do not justify a giant, unused global dependency list.
- Review transitive pinning and version overrides intentionally; a central version file does not remove compatibility testing.
- Centralize only when multiple projects or consistent update policy make it valuable. For a tiny single-project repo, ordinary package references may be simpler.
- Use package lock files or source mapping only as part of an explicit reproducibility or supply-chain policy.

## Rules
- Never create project boundaries without a reason that can be explained in terms of ownership, reuse, deployment, or enforcement.
- Never let project references form cycles.
- Never put secrets or machine-specific paths in shared project files.
- Never assume a solution folder enforces an architecture rule.
- Keep `global.json`, `Directory.Build.*`, and `Directory.Packages.props` policies discoverable and tested.

## Done when
- Each project has a clear responsibility and valid dependency direction.
- Shared properties and package versions have one intentional source.
- SDK selection and project-reference policy are documented where needed.
- The full solution restores and builds under the selected SDK.

## Sources
- [Customize your build](https://learn.microsoft.com/en-us/visualstudio/msbuild/customize-your-build)
- [Central Package Management](https://learn.microsoft.com/en-us/nuget/consume-packages/central-package-management)
- [`global.json` overview](https://learn.microsoft.com/en-us/dotnet/core/tools/global-json)

Last verified: .NET SDK 10, 2026-12-23.
