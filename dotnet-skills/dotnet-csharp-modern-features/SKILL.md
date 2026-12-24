---
name: dotnet-csharp-modern-features
description: Use when writing new C# or modernizing syntax in an existing project. Covers version-aware C# features and choosing idioms that improve clarity. Not for nullable analysis and migration (see dotnet-csharp-nullable-reference-types).
---

# C# Modern Features

## Scope
In: selecting and applying C# language features with respect to project targets.
Out (see other skills): nullable annotations and migration → dotnet-csharp-nullable-reference-types.

## Workflow
1. **Inspect the project first.** Read `TargetFramework` or `TargetFrameworks`, `LangVersion`, nullable settings, and shared build properties before proposing syntax.
2. **Check the feature floor.** Confirm the feature's minimum C# version and runtime/library requirements in the language reference. For multi-targeted projects, use only syntax supported by every target or isolate it behind conditional compilation.
3. **Choose by clarity.** Prefer the simplest form that makes intent and invariants clear. Do not modernize syntax merely because a newer feature exists.
4. **Make a narrow change.** Keep transformations behavior-preserving; retain public API shape unless the task requests a design change.
5. **Verify.** Build all target frameworks and run the relevant tests; inspect analyzer and nullable diagnostics rather than suppressing them.

## Feature selection
| Need | Consider | Check before using |
|---|---|---|
| Model data with value equality | `record` or `record struct` | Equality is based on declared members; referenced mutable members remain mutable. |
| Express branching over known shapes | Pattern matching or a `switch` expression | Keep cases readable and handle the expected set of inputs. |
| Initialize a collection concisely | Collection expressions | The target type and overload resolution are unambiguous. |
| Reduce namespace and startup boilerplate | File-scoped namespaces, global usings, top-level statements | The project is an application or library where the convention fits. |
| Define an extension API | Extension methods or C# 14 extension members | The compiler and target framework support the chosen syntax and APIs. |
| Avoid repeated allocations in a measured hot path | `Span<T>` / `ReadOnlySpan<T>` | Lifetime and escape restrictions are understood; benchmark first. |

## Practical decisions
- Use a named type instead of a tuple when the values need domain meaning, validation, or a stable public contract.
- Use a `switch` expression for a small, closed decision; prefer polymorphism or a dedicated strategy when behavior is open-ended or independently extensible.
- Use primary constructors only when the parameter-to-state relationship stays obvious. A class primary-constructor parameter is not automatically a property.
- Keep constructors, factories, and required members aligned with the invariants the type must preserve.
- Treat `LangVersion` as a project compatibility choice. Avoid `preview` for production code unless the project deliberately accepts that risk.
- Collection expressions need a target type; make that type explicit when overload resolution or the intended collection is unclear.
- A record's generated equality includes its declared data, not deep value equality for every referenced object.
- `required` enforces initialization at compile time for callers; it does not replace runtime validation of untrusted input.
- C# 14 extension members require a compiler that supports C# 14; do not assume they are available merely because the app runs on a recent runtime.
- Multi-target libraries should test their lowest supported TFM as well as their newest target.
- Keep before-and-after examples small enough that the readability improvement is apparent.
- Prefer an established project convention over introducing multiple competing syntax styles.

## Rules
- Never assume a compiler version from the installed IDE; check the SDK and project configuration.
- Never use a language feature unsupported by any declared target framework.
- Prefer features that reduce accidental complexity, not features that merely shorten code.
- Do not present records as deeply immutable when they expose mutable objects.
- Re-check feature status and syntax against Microsoft documentation before changing this skill.

## Done when
- The target frameworks and language version are known.
- Every introduced feature is supported by those targets and serves a stated readability or correctness goal.
- The full target-framework build and relevant tests pass.
- No public API or behavior changed unintentionally.

## Sources
- [What's new in C# 14](https://learn.microsoft.com/en-us/dotnet/csharp/whats-new/csharp-14)
- [Configure the C# language version](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/configure-language-version)
- [Introducing C# 14](https://devblogs.microsoft.com/dotnet/introducing-csharp-14/)

Last verified: .NET 10 / C# 14, 2026-12-23.
