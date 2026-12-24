---
name: dotnet-csharp-nullable-reference-types
description: Use when enabling or resolving nullable reference type analysis in C#. Covers nullable context, annotations, warning triage, and incremental adoption. Not for choosing general C# language features (see dotnet-csharp-modern-features).
---

# C# Nullable Reference Types

## Scope
In: static null-state analysis, public nullability contracts, and safe adoption in existing code.
Out (see other skills): general C# syntax and feature selection → dotnet-csharp-modern-features.

## Workflow
1. **Establish the boundary.** Inspect project-level `<Nullable>` settings and any `#nullable` directives. Determine whether the task is new code, a library API, or migration of an existing project.
2. **Enable deliberately.** Prefer a project-level nullable context for new projects. For a migration, adopt a bounded project or file at a time and keep the warnings visible.
3. **State the contract.** Mark a reference nullable only when `null` is a valid value. For public APIs, align parameter annotations, return values, and XML documentation.
4. **Fix causes, not symptoms.** Add guards, initialize members, narrow nullable values, or correct the type contract. Use flow-analysis attributes only when the implementation's behavior justifies them.
5. **Verify.** Build the affected projects with nullable warnings enabled and exercise boundary cases such as missing input, deserialization, and empty database results.

## Nullability decisions
- Use `T` when the value must be non-null after construction or method entry; use `T?` when absence is part of the contract.
- Use `ArgumentNullException.ThrowIfNull` at runtime boundaries that accept non-null arguments from callers.
- Use `required` or a constructor parameter when callers must provide a value; neither makes deserialized or external input trustworthy by itself.
- Use `[NotNullWhen]`, `[MaybeNull]`, `[MemberNotNull]`, and related attributes to describe behavior the compiler cannot infer from the implementation.
- Keep a `TryGet`-style method's return value, `out` value, and null-state annotations consistent.
- Nullable annotations communicate contracts to compilers and callers; they do not insert runtime checks.
- A non-nullable property populated by a serializer still needs validation at the input boundary.

## Warning triage
| Warning pattern | Prefer | Avoid |
|---|---|---|
| Possible null argument or return | Correct the flow or contract; guard at the boundary | Adding `!` without proving non-null |
| Member may be null after construction | Initialize it or require it from the caller | `null!` as a blanket initializer |
| Legacy API has unknown annotations | Add a checked adapter or narrow suppression | Disabling nullable analysis for the whole project |
| Generic type may be null | Express the actual constraint, such as `where T : notnull` | Assuming `T` is a reference type |

## Migration procedure
1. Turn on nullable analysis for a small, bounded set of code.
2. Fix warnings in production code and tests; do not treat warning suppression as migration completion.
3. Inspect serialization, ORM, reflection, and dependency-injection boundaries, where runtime construction may not follow ordinary constructors.
4. Add focused tests for null input, absent values, and failed lookups.
5. Expand the enabled region only after the previous region has a clear warning baseline.

## Rules
- Nullable reference types are compiler analysis, not runtime null checks.
- Never use the null-forgiving operator to silence a warning unless a nearby invariant proves the value is non-null.
- Never infer that external data is valid merely because its C# property is non-nullable.
- Keep suppression local, justified, and removable; do not hide unrelated nullable warnings.
- Verify framework and annotation behavior against the targeted SDK.

## Done when
- The nullable context and migration boundary are explicit.
- Public and internal contracts accurately distinguish absent from required values.
- Remaining suppressions have local justifications.
- Relevant builds and boundary tests pass without new unexplained nullable warnings.

## Sources
- [Nullable reference types](https://learn.microsoft.com/en-us/dotnet/csharp/nullable-references)
- [Resolve nullable warnings](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/compiler-messages/nullable-warnings)
- [Nullable static-analysis attributes](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/attributes/nullable-analysis)

Last verified: .NET 10 / C# 14, 2026-12-23.
