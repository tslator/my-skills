---
name: dotnet-csharp-error-handling
description: Use when designing failure behavior or handling exceptions in C# code. Covers expected versus exceptional failures, propagation, catch boundaries, and result-style APIs. Not for async execution and cancellation mechanics (see dotnet-csharp-async-await).
---

# C# Error Handling

## Scope
In: choosing and implementing failure contracts at method, application, and library boundaries.
Out (see other skills): task composition and cancellation mechanics → dotnet-csharp-async-await.

## Workflow
1. **Classify the outcome.** Decide whether the caller routinely branches on this condition. Expected alternatives belong in the API contract; exceptional failures use exceptions.
2. **Choose one clear contract per boundary.** Use an established `Try` pattern, a result type, or exceptions as appropriate. Do not mix styles without a conversion point.
3. **Catch only to act.** Catch an exception only when this layer can recover, add useful context, translate the abstraction, or report and terminate. Otherwise let it propagate.
4. **Preserve diagnostic information.** Use `throw;` to rethrow; when translating, retain the original as `InnerException` and avoid exposing sensitive values.
5. **Map failures at the owning boundary.** Convert domain/application failures into protocol or user-facing responses at the application edge, not throughout lower layers.
6. **Verify.** Exercise expected alternatives and unexpected failures; confirm the caller receives an accurate outcome and diagnostic details remain available to trusted logs.

## Choosing a failure contract
| Situation | Prefer | Why |
|---|---|---|
| A routine lookup may not find an item | `TryGet...`, nullable result, or a result type | The caller can branch without exception control flow. |
| Input violates a method precondition | Argument exception or explicit validation result | The API makes the invalid boundary clear. |
| A dependency or invariant fails unexpectedly | A specific exception | The caller cannot treat the operation as an ordinary alternative. |
| A domain operation has expected business rejection | A result type when the caller must handle named outcomes | The alternatives are explicit and composable. |

## Catch and report
- Catch the narrowest useful exception type. Catch `Exception` only at a genuine process or request boundary that has a deliberate final policy.
- Preserve stack traces with `throw;`; `throw ex;` resets the original throw location.
- Use exception filters when the handling decision depends on the exception and the handler can act.
- Do not log and rethrow at every layer. Log once where the failure is handled or becomes an operational event.
- Avoid putting secrets, tokens, personal data, or entire untrusted payloads in exception messages and logs.
- Translate exceptions to stable public errors at the boundary; do not expose stack traces or implementation details to clients.

## Contested choice: exceptions or results
- Prefer exceptions for unexpected failures and violations the caller cannot routinely resolve.
- Prefer explicit result values when expected business alternatives are part of normal control flow and callers need to handle each.
- Consider consistency, ergonomics, observability, and whether callers can accidentally ignore a returned failure.
- Do not adopt a result library solely for syntax; check maintenance, license, and ecosystem fit before adding a dependency.

## Rules
- Never swallow an exception silently or use a broad catch as a success-shaped fallback.
- Never use exceptions as the ordinary branch for high-frequency expected outcomes.
- Never replace a caught exception without preserving it when its diagnostic context matters.
- Never log the same failure repeatedly while it propagates unchanged.
- Never claim an operation succeeded when recovery or fallback failed.

## Done when
- Expected and exceptional outcomes have an explicit contract.
- Every catch block recovers, translates, terminates, or reports with a clear policy.
- Rethrow and translation preserve useful diagnostic context.
- Public errors omit secrets and internal stack details.
- Tests cover both expected failure alternatives and an unexpected failure path.

## Sources
- [Best practices for exceptions](https://learn.microsoft.com/en-us/dotnet/standard/exceptions/best-practices-for-exceptions)
- [Task exception handling](https://learn.microsoft.com/en-us/dotnet/standard/asynchronous-programming-patterns/task-exception-handling)
- [Functional error handling with the Result pattern](https://milanjovanovic.tech/blog/functional-error-handling-in-dotnet-with-the-result-pattern)

Last verified: .NET 10 / C# 14, 2026-12-23.
