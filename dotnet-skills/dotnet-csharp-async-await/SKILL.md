---
name: dotnet-csharp-async-await
description: Use when implementing or diagnosing asynchronous C# operations. Covers Task-based flow, cancellation, bounded concurrency, and async API design. Not for exception and result policy (see dotnet-csharp-error-handling).
---

# C# Async and Await

## Scope
In: asynchronous APIs, task composition, cancellation, and request-independent async correctness.
Out (see other skills): failure taxonomy and exception-versus-result policy → dotnet-csharp-error-handling.

## Workflow
1. **Identify the operation.** Use asynchronous APIs for naturally asynchronous I/O; do not wrap synchronous work in `Task.Run` to make its API appear nonblocking.
2. **Keep the call chain async.** Return `Task` / `Task<T>` and await dependencies instead of blocking with `.Result`, `.Wait()`, or `GetAwaiter().GetResult()`.
3. **Propagate cancellation.** Accept a `CancellationToken` on cancellable public operations and forward it to underlying APIs. Treat cancellation as a distinct completion path.
4. **Choose the composition.** Await sequentially when order or shared state requires it. Use `Task.WhenAll` for independent work only when concurrent resource use is acceptable.
5. **Bound parallel work.** Apply an explicit concurrency limit when processing a potentially large or unbounded input; do not start one task per item without assessing resource limits.
6. **Verify.** Test success, failure, cancellation, and shutdown paths. Check that every started task is awaited, tracked, or deliberately transferred to a durable worker system.

## API and composition choices
- Prefer `Task` / `Task<T>` for most async APIs. Use `ValueTask` only when measurements show synchronous completion is common and callers can follow its consumption rules.
- Use `async void` only for event handlers that require that signature; other async methods should return an awaitable task.
- Use `IAsyncEnumerable<T>` when incremental asynchronous production benefits callers; document cancellation and disposal behavior.
- Add `Async` to names of public methods that return task-like values, unless an established framework convention says otherwise.
- Use `ConfigureAwait(false)` when writing reusable libraries that do not need a caller's context. UI code must resume on its required context; ASP.NET Core ordinarily has no classic request synchronization context, but library policy still matters.
- Avoid `Task.Run` for I/O-bound work. For CPU-bound work, use it only when offloading is required by the caller's execution model and the workload merits another thread.

## Cancellation and ownership
- Cancellation is cooperative: check or forward the token at meaningful waits and loop boundaries.
- Do not convert `OperationCanceledException` into a successful result unless the API explicitly defines that behavior.
- A timeout is a cancellation policy; distinguish the caller's cancellation from an internal timeout when the distinction matters.
- Do not fire-and-forget request work that captures scoped services or can outlive the request. Use a hosted/background-work mechanism with explicit ownership and failure reporting.
- For `Task.WhenAny`, observe and handle the task that completed; cancel or otherwise account for the remaining tasks.
- For `Task.WhenAll`, await the aggregate task to observe failure; inspect its exception collection when every individual failure matters.
- When adding a timeout with `WaitAsync`, decide whether the underlying operation should also receive cancellation.
- Dispose cancellation sources you create after all operations using their tokens have completed.
- Do not use `Thread.Sleep` to coordinate asynchronous work; await a signal or task completion instead.
- If an API has both synchronous and asynchronous forms, do not implement the async form by blocking on the synchronous form.
- Treat continuations as concurrent unless the API guarantees otherwise; do not depend on inline continuation execution.

## Rules
- Never synchronously block on an incomplete task in normal application flow.
- Never use `async void` outside event-handler signatures.
- Never drop a task whose failure or completion matters.
- Never create unbounded parallelism without an explicit resource budget.
- Do not await the same `ValueTask` more than once unless its contract explicitly permits it.
- Do not add `Task.Run` around asynchronous I/O.

## Done when
- The operation stays asynchronous through the relevant call chain.
- Cancellation is accepted and forwarded where supported.
- Concurrent work has a justified bound and clear ownership.
- Failures and cancellation are observable by the caller or owning worker.
- Async tests complete deterministically without timing sleeps.

## Sources
- [Asynchronous programming](https://learn.microsoft.com/en-us/dotnet/csharp/asynchronous-programming/)
- [Task exception handling](https://learn.microsoft.com/en-us/dotnet/standard/asynchronous-programming-patterns/task-exception-handling)
- [ConfigureAwait in .NET 8](https://blog.stephencleary.com/2023/11/configureawait-in-net-8.html)

Last verified: .NET 10 / C# 14, 2026-12-23.
