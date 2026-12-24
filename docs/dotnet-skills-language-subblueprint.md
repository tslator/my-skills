# .NET & C# Skills Collection — Language & Coding Sub-Blueprint

Expands §4.1 of `dotnet-skills-blueprint.md`. Input for an AI agent authoring the **language-area skills** (C# and core .NET coding). It defines the skill set, per-skill scope, key content points, contested topics, pitfalls, and sources. It does not contain the skills themselves. Follow the template, naming, and registry rules in the main blueprint and the router document (area prefix: `lang`; skill names may use the `csharp-` prefix).

Target: .NET 10 LTS / C# 14 (note .NET 8 / C# 12 differences, and .NET Framework / older C# where relevant to legacy code). Verify every version-specific claim against Microsoft Learn, the C# language reference, `dotnet/csharplang` proposals, and the `dotnet/runtime` repository before writing it. C# feature availability by version must be stated accurately; if unsure, mark "verify".

---

## 1. Area Principles

1. **Correctness before cleverness.** Prefer clear, idiomatic code; show clever features only where they earn their keep.
2. **Modern by default, legacy-aware.** Examples use current idioms (file-scoped namespaces, nullable reference types, records, pattern matching, collection expressions). Each skill notes the minimum language/runtime version for each feature and the older equivalent.
3. **Semantics over syntax.** Explain what the compiler and runtime do (allocation, boxing, state machines, equality, closure capture) so guidance is principled, not cargo-cult.
4. **Measure performance claims.** Performance advice states when it matters (hot paths) and how to verify it (BenchmarkDotNet, allocations profiling). Default to readability elsewhere.
5. **Design for testability and API clarity.** Public API surface decisions (nullability, immutability, async naming, cancellation) are treated as design decisions.
6. **Fair representation of experts.** Jon Skeet, Marc Gravell, Stephen Cleary, Zoran Horvat, and others sometimes differ in emphasis; capture criteria rather than a single verdict, and verify attributions.
7. **Compile-checked examples.** Every code sample should compile conceptually on the stated version; where tooling is available, compile it.

---

## 2. Skill Set Overview

| # | Skill name (proposed) | Depends on | Primary voices / sources to consult |
|---|---|---|---|
| 1 | `csharp-modern-features` | — | Jon Skeet, Mads Torgersen, Microsoft Learn "What's new in C#", Nick Chapsas, Bill Wagner |
| 2 | `csharp-nullable-reference-types` | — | Microsoft Learn, Jon Skeet, Andrew Lock, Mads Torgersen |
| 3 | `csharp-types-immutability-value-semantics` | 1 | Zoran Horvat, Jon Skeet, Microsoft Learn (records, structs), Marc Gravell |
| 4 | `csharp-error-handling` | 1 | Zoran Horvat, Milan Jovanović, Microsoft Learn, Jon Skeet, Scott Wlaschin |
| 5 | `csharp-async-await` | — | Stephen Cleary, David Fowler (AsyncGuidance), Stephen Toub, Jon Skeet, Microsoft Learn |
| 6 | `csharp-concurrency-synchronization` | 5 | Stephen Cleary, Stephen Toub, Joe Albahari (*Threading in C#*) |
| 7 | `csharp-linq` | 1 | Jon Skeet (*Edulinq*), Microsoft Learn, Marc Gravell, Nick Chapsas |
| 8 | `csharp-collections-equality-hashing` | 3 | Jon Skeet, Microsoft Learn, Stephen Toub, Marc Gravell |
| 9 | `csharp-strings-text-globalization` | — | Jon Skeet, Microsoft Learn (globalization), Stephen Toub |
| 10 | `csharp-dates-and-time` | — | Jon Skeet (Noda Time), Microsoft Learn (`TimeProvider`), Stephen Toub |
| 11 | `csharp-memory-performance` | 3, 8 | Marc Gravell, Stephen Toub, Adam Sitnik, Nick Chapsas, Microsoft Learn |
| 12 | `csharp-generics-delegates-events` | 1 | Jon Skeet (*C# in Depth*), Microsoft Learn |
| 13 | `csharp-resource-management-disposal` | 5 | Microsoft Learn, Stephen Cleary, Jon Skeet |
| 14 | `csharp-reflection-source-generators-aot` | 1 | Microsoft Learn (source generators, trimming, AOT), Andrew Lock, Marc Gravell, Stephen Toub |
| 15 | `csharp-code-style-naming-analyzers` | — | Microsoft Learn (Framework Design Guidelines, conventions), Scott Hanselman (tooling), Tim Corey (clean basics) |
| 16 | `csharp-api-design-public-surface` | 2, 3, 4 | Jon Skeet, Framework Design Guidelines (Cwalina/Abrams), Microsoft Learn |
| 17 | `csharp-logging-and-diagnostics-in-code` (cross-links web/arch observability) | — | Microsoft Learn (`ILogger`), Andrew Lock |
| 18 | `csharp-serialization-json` | 1, 14 | Microsoft Learn (`System.Text.Json`), Marc Gravell, Stephen Toub |
| 19 | `csharp-io-files-streams-http` | 5, 13 | Microsoft Learn, Stephen Toub, Marc Gravell (Pipelines) |
| 20 | `csharp-refactoring-and-code-smells` (shared with pattern area; one canonical owner) | 1 | Zoran Horvat, Martin Fowler, Jimmy Bogard |
| 21 | `csharp-legacy-and-version-compat` | 1 | Microsoft Learn, .NET breaking-changes docs |

Notes:
- Skill 20 overlaps with the pattern area (refactoring/smells); the registry must record one canonical owner and a pointer.
- Skill 17 touches observability owned elsewhere; this skill covers in-code usage only (log message templates, scopes, source-generated logging).
- Dependency injection, configuration, and validation live in the pattern/web areas, not here.

---

## 3. Per-Skill Specifications

Each spec lists: **Scope**, **Core guidance topics**, **Decision guide**, **Pitfalls**, **Examples to include**, **Review checklist items**.

### 3.1 `csharp-modern-features`
- **Scope:** a version-aware tour of modern C# features and when to use them, organized by problem solved rather than release.
- **Core topics:**
  - Records (class/struct), `with` expressions, positional vs. nominal; `init`, `required`; primary constructors (classes/structs, capture semantics — verify warnings and pitfalls); file-scoped namespaces; global usings; top-level statements (and when not to).
  - Pattern matching: type, property, relational, list, logical patterns; `switch` expressions; `is not null`; exhaustive matching and compiler warnings.
  - Collection expressions and spread; `params` collections (verify version); raw string literals; interpolated string improvements; `nameof`; `default` literals; target-typed `new`.
  - Local functions and static lambdas; lambda improvements (default parameters, natural types); `ref`/`in`/`out`, `ref struct`, `scoped`.
  - `field` keyword and extension members (C# 13/14 — **verify exact status and syntax**); `Lock` type and `lock` statement (verify version); `Index`/`Range`.
  - Deconstruction, tuples (named, when to prefer types); `using` declarations; `readonly` members.
  - Language version selection and `LangVersion`; per-feature minimum versions table.
- **Decision guide:** record vs. class vs. struct; tuple vs. dedicated type; switch expression vs. polymorphism; primary constructor vs. explicit constructor.
- **Pitfalls:** primary-constructor parameters captured as mutable state; records with mutable properties; overusing pattern matching to replace polymorphism; `var` obscuring intent; top-level statements in libraries; collection expression target-type surprises.
- **Examples:** before/after modernizations; a switch expression replacing nested ifs; record with validation via factory.
- **Review checklist:** modern idioms used where they clarify; `LangVersion` explicit; no features beyond project's target.

### 3.2 `csharp-nullable-reference-types`
- **Scope:** using NRT effectively in new and migrated code.
- **Core topics:** enabling (`<Nullable>enable</Nullable>`), per-file/`#nullable` directives, warnings as errors; annotation attributes (`NotNull`, `MaybeNull`, `NotNullWhen`, `MemberNotNull`, `AllowNull`, `DisallowNull`, `DoesNotReturn`); `required` members and constructors to satisfy non-null; null-forgiving operator discipline; `?` on generics (`T?`, `where T : notnull`); interop with EF Core, serialization, DI, and DTOs (`required`, `init`); `ArgumentNullException.ThrowIfNull`; null-conditional operators and `??`/`??=`; migration strategy for legacy code (project by project, file by file); nullable and records.
- **Decision guide:** guard clauses vs. trust the annotations; `required` vs. constructor parameter; `null` vs. Option/empty object vs. exception.
- **Pitfalls:** blanket `!`; nullable disabled "temporarily" forever; suppressing warnings with pragmas; DTOs initialized with `null!`; assuming runtime enforcement of NRT.
- **Examples:** annotating a `TryGet` method; migrating a legacy class; EF entity with required navigation.

### 3.3 `csharp-types-immutability-value-semantics`
- **Scope:** choosing and designing types: classes, structs, records, and immutability.
- **Core topics:** reference vs. value semantics; when to use structs (small, immutable, short-lived, `readonly struct`); defensive copies and `in` parameters; record equality semantics; `sealed` by default; init-only and immutable collections; value objects in C#; `Equals`/`GetHashCode` basics (link collections skill); inheritance vs. composition; interfaces vs. abstract classes; default interface methods (caution); static abstract interface members and generic math (when appropriate); enums (flags, defaults, validation, string conversion, `[Flags]` naming); `IDisposable` with structs.
- **Decision guide:** class vs. struct vs. record vs. record struct; mutable vs. immutable; interface vs. abstract base.
- **Pitfalls:** large or mutable structs; boxing via interfaces; mutable structs in collections; records holding mutable collections while claiming immutability; enums lacking a zero meaning; non-sealed public classes with no extension intent.
- **Examples:** value object (`Money`/`EmailAddress`) with factory; `readonly record struct` for an ID.

### 3.4 `csharp-error-handling`
- **Scope:** reporting and handling failures in application and library code.
- **Core topics:** exceptions for exceptional/unexpected conditions vs. results for expected failures; guard clauses and argument validation (`ArgumentNullException.ThrowIfNull`, `ArgumentOutOfRangeException.ThrowIfNegative`, etc.); exception types (use framework types, create custom only with a consumer need); preserving stack traces (`throw;`), exception filters (`when`), `finally`; avoiding catch-all and swallowing; `TryXxx` pattern; `Result<T>`/`Option<T>` patterns and library options (hand-rolled, `ErrorOr`, `FluentResults`, `OneOf` — verify maintenance); error types and codes; mapping errors to HTTP (`ProblemDetails`, link api-design); `AggregateException` and async exceptions; cancellation is not an error; exception performance cost and throw-heavy flows; global exception handling (`IExceptionHandler`, link web); logging exceptions once.
- **Decision guide:** exception vs. Result per boundary (domain/application/API/library); `TryParse`-style vs. throwing; custom exceptions vs. error values.
- **Pitfalls:** exceptions for control flow; `catch (Exception) { }`; `throw ex;`; losing inner exceptions; Result types ignored by callers; mixing both styles inconsistently; logging and rethrowing at every layer.
- **Contested:** exceptions vs. Result — present Horvat/Jovanović-style functional leanings and the mainstream .NET exception conventions with criteria; no flat verdict.
- **Examples:** a validated factory returning Result; exception filter; consistent mapping to ProblemDetails.

### 3.5 `csharp-async-await`
- **Scope:** correct asynchronous programming with `Task`/`ValueTask`.
- **Core topics:** what `async` does (state machine, context capture); async all the way; never block (`.Result`, `.Wait()`, `GetAwaiter().GetResult()`) and sync-over-async deadlocks; `async void` (event handlers only); `Task` vs. `ValueTask` (and its usage rules); `Task.Run` for CPU-bound work, not for I/O or fake async; `ConfigureAwait(false)` guidance for libraries vs. ASP.NET Core apps and UI apps (verify current guidance); cancellation (`CancellationToken` plumbing, linked tokens, `OperationCanceledException`, timeouts via `CancelAfter`/`WaitAsync`); `Task.WhenAll`/`WhenAny`/`WhenEach` (verify new APIs), exception handling with multiple tasks; `IAsyncEnumerable<T>` with `await foreach`, `[EnumeratorCancellation]`; `IAsyncDisposable`; async lambdas; avoiding fire-and-forget; async in constructors (factory pattern) and in properties; elision of `async/await` trade-offs; `TaskCompletionSource` with `RunContinuationsAsynchronously`; `Parallel.ForEachAsync`; `PeriodicTimer`; naming (`Async` suffix); testing async code.
- **Decision guide:** `Task` vs. `ValueTask`; `WhenAll` vs. sequential vs. `Parallel.ForEachAsync`; `ConfigureAwait(false)` yes/no by project type; elide `await` or not.
- **Pitfalls:** deadlocks from blocking; unobserved exceptions in fire-and-forget; capturing request-scoped objects in background tasks; `async` methods that never await; unbounded parallelism; missing cancellation in loops; `Task.Run` wrapping async I/O; awaiting `ValueTask` twice.
- **Contested:** `ConfigureAwait(false)` in modern ASP.NET Core vs. library code — present Cleary/Toub/Fowler guidance with criteria.
- **Examples:** deadlock repro and fix; cancellation plumbing end to end; bounded parallelism with `Parallel.ForEachAsync` or `SemaphoreSlim`.
- **Review checklist:** no blocking calls; `CancellationToken` accepted and forwarded; no `async void`; `Async` naming; exceptions observed.

### 3.6 `csharp-concurrency-synchronization`
- **Scope:** shared-state concurrency, synchronization, and thread safety.
- **Core topics:** thread-safety as a design property (document it); `lock`/`Lock`, `Monitor`, `Interlocked`, `volatile` and memory model basics; `SemaphoreSlim` (async-friendly), `ReaderWriterLockSlim`, async locks and why `lock` cannot span `await`; concurrent collections (`ConcurrentDictionary` pitfalls like `GetOrAdd` factory execution, `Lazy<T>` wrapper); `Channel<T>` producer/consumer (bounded vs. unbounded, backpressure); `Lazy<T>` and thread-safe initialization; immutability as the best synchronization; `Task` parallelism vs. data parallelism (`Parallel.For`, PLINQ — when worthwhile); dataflow (TPL Dataflow) overview; actors/mailbox pattern with channels; deadlock, livelock, race condition diagnosis; thread pool starvation (symptoms and tools); `AsyncLocal<T>` and context flow; testing concurrent code.
- **Decision guide:** lock vs. `Interlocked` vs. concurrent collection vs. channel vs. immutable snapshot.
- **Pitfalls:** locking on `this`/strings/types; check-then-act on concurrent collections; holding locks while calling unknown code; unbounded channels; sharing `Random` or non-thread-safe types; double-checked locking mistakes.
- **Examples:** bounded channel pipeline; thread-safe lazy cache with `ConcurrentDictionary<Key, Lazy<Task<T>>>`.

### 3.7 `csharp-linq`
- **Scope:** effective LINQ to Objects (LINQ to Entities lives in the data area).
- **Core topics:** deferred vs. immediate execution; multiple enumeration problems; materialization (`ToList`, `ToArray`, `ToFrozenSet` where apt); `IEnumerable` vs. `IQueryable` boundary; closures captured in queries; readability vs. loops; allocation and delegate costs; newer operators (`CountBy`, `AggregateBy`, `Index`, `Shuffle`—**verify versions**); `GroupBy`/`ToLookup`/`ToDictionary` choices and duplicate-key behavior; `OrderBy` stability and `ThenBy`; `Any()` vs. `Count() > 0`; `FirstOrDefault`/`Single` semantics; query vs. method syntax; custom iterators with `yield`; PLINQ caution; `Zip`, `Chunk`, `Distinct`/`DistinctBy`, `MinBy`/`MaxBy`.
- **Decision guide:** LINQ vs. loop on hot paths; query syntax vs. method syntax; lazy vs. materialized return types.
- **Pitfalls:** repeated enumeration of expensive sequences; side effects in lambdas; modifying collection while enumerating; `Count()` on lazy sequences repeatedly; returning deferred queries bound to disposed resources.
- **Examples:** fixing a multiple-enumeration bug; replacing nested loops with `GroupBy`/`Join`.

### 3.8 `csharp-collections-equality-hashing`
- **Scope:** picking collections and implementing equality correctly.
- **Core topics:** `List<T>`, `Dictionary`, `HashSet`, `SortedDictionary`, `Queue`/`Stack`, `LinkedList`, `PriorityQueue`; immutable (`ImmutableArray`, `ImmutableList`) and frozen (`FrozenDictionary`/`FrozenSet`) collections and when each fits; read-only interfaces (`IReadOnlyList<T>` vs. `IEnumerable<T>` in APIs); capacity and growth; `CollectionsMarshal` (advanced); `Equals`/`GetHashCode` contract, `IEquatable<T>`, `IEqualityComparer<T>`, `HashCode.Combine`, mutable keys; `IComparable<T>`/`IComparer<T>`; string comparers (`StringComparer.OrdinalIgnoreCase`); records and equality; return types for collection-returning methods (empty not null); exposing collections safely from classes; `Dictionary` TryGetValue patterns; `ref` access via `CollectionsMarshal.GetValueRefOrAddDefault`.
- **Decision guide:** which collection per access pattern; mutable vs. immutable vs. frozen; `IEnumerable` vs. `IReadOnlyCollection` parameters and returns.
- **Pitfalls:** overriding `Equals` without `GetHashCode`; mutable fields in hash code; `List.Contains` in hot loops; culture-sensitive string keys; exposing internal mutable lists; assuming dictionary ordering.
- **Examples:** correct `IEquatable<T>` implementation; frozen lookup table built at startup.

### 3.9 `csharp-strings-text-globalization`
- **Scope:** strings, text processing, culture, and encoding.
- **Core topics:** immutability and concatenation; `StringBuilder` and `string.Create`; interpolation (and `DefaultInterpolatedStringHandler`); raw literals; `string.Join`/`Split` options; `Span<char>`/`ReadOnlySpan<char>` slicing; comparison correctness (`StringComparison`, ordinal vs. culture; Turkish-I problem); `ToUpperInvariant` for normalization; `CultureInfo.InvariantCulture` for parse/format of data; `IFormatProvider`; `CompositeFormat`; `SearchValues`; regex (`[GeneratedRegex]`, timeouts, ReDoS awareness, `RegexOptions`); encoding (UTF-8 default, BOM, `Encoding`); Unicode (grapheme clusters, `Rune`, normalization); `TextInfo`/`CompareInfo`; localization (`IStringLocalizer`) pointers; secure string handling notes (no `SecureString` for new code — verify guidance).
- **Decision guide:** ordinal vs. culture-aware; regex vs. span parsing; `StringBuilder` vs. concatenation vs. interpolation.
- **Pitfalls:** culture-dependent parsing in servers; `ToLower()` for comparisons; concatenation in loops; catastrophic regex backtracking; assuming one char = one user-visible character.
- **Examples:** generated regex with timeout; invariant-culture serialization of numbers.

### 3.10 `csharp-dates-and-time`
- **Scope:** correct date/time handling and testable time.
- **Core topics:** `DateTime` kinds and their pitfalls vs. `DateTimeOffset`; `DateOnly`/`TimeOnly`; `TimeSpan` ranges; UTC-at-rest and local-at-edge; time zones (`TimeZoneInfo`, IANA vs. Windows IDs and conversions on .NET); DST edge cases (ambiguous/invalid times); recurring events and scheduling semantics; `TimeProvider` abstraction (and `FakeTimeProvider` for tests); `Stopwatch`/`Stopwatch.GetElapsedTime` for durations; ISO 8601 formatting and parsing; Noda Time as an alternative (criteria for adopting); storing in databases (link data skills); serialization formats; leap seconds not modeled; avoiding `DateTime.Now`/`UtcNow` directly in domain logic.
- **Decision guide:** `DateTimeOffset` vs. `DateTime` vs. `Instant` (Noda Time); `TimeProvider` vs. custom clock.
- **Pitfalls:** `DateTime.Now` in servers; storing local times; subtracting local times across DST; parsing without culture/format; date-only values stored as midnight datetimes; time zone conversion by fixed offset.
- **Examples:** a testable service using `TimeProvider`; scheduling "9am local daily" correctly.
- **Contested:** built-in types vs. Noda Time — Skeet's rationale and counterweights (dependency, interop).

### 3.11 `csharp-memory-performance`
- **Scope:** allocation-aware and high-performance C# for hot paths.
- **Core topics:** methodology first (profile, benchmark, then optimize); stack vs. heap, boxing, closures, params arrays, hidden allocations; `Span<T>`, `ReadOnlySpan<T>`, `Memory<T>`, `stackalloc`; `ArrayPool<T>`, `ObjectPool<T>`, `StringBuilder` pooling; `ref struct`s and restrictions; `ValueTask`; struct design and copy costs; avoiding LINQ/delegates in tight loops (when it matters); `System.IO.Pipelines`, `Utf8` APIs and `Utf8JsonWriter`; GC modes (workstation/server, concurrent), LOH, generations, `GC.GetAllocatedBytesForCurrentThread`; `IDisposable` and finalizers cost; `SearchValues`, vectorization (`Vector<T>`, `Vector128`) overview; `Unsafe`/`MemoryMarshal` as last resort; JIT behaviors (tiered compilation, PGO, inlining, `AggressiveInlining` caution); `sealed` and devirtualization; static readonly and `FrozenDictionary`; `BenchmarkDotNet` correctness (link benchmarking skill); `dotnet-counters`/`dotnet-trace`/PerfView/profilers.
- **Decision guide:** `Span` vs. arrays vs. `Memory`; pooling vs. allocating; class vs. struct in a hot path; when to stop optimizing.
- **Pitfalls:** optimizing without measuring; returning pooled arrays still in use; `stackalloc` of unbounded size; spans across `await`; premature use of `unsafe`; micro-benchmark artifacts; pooling tiny objects (cost > benefit).
- **Examples:** allocation-free parsing with spans; benchmark showing the before/after.
- **Voices:** represent Gravell/Toub/Sitnik practices; emphasize "only on hot paths".

### 3.12 `csharp-generics-delegates-events`
- **Scope:** abstraction mechanisms in the language.
- **Core topics:** generics with constraints (`where`, `notnull`, `new()`, `allows ref struct` — verify), variance (`in`/`out`) for interfaces and delegates; generic math and static abstract members; delegates (`Func`, `Action`, `Predicate`), lambdas and closures (capture semantics, loop variables, static lambdas); events (`EventHandler<T>`, memory leaks from subscriptions, weak events, thread-safe raising); extension methods (design rules, discoverability, namespacing); `Lazy<T>`; `IEnumerable`/iterators/`yield` mechanics; operator overloading guidelines; attributes (custom, usage); `dynamic` (rarely).
- **Pitfalls:** event handler leaks; capturing mutable state in closures; over-constrained or over-generic APIs; extension methods polluting `object`/`string` broadly.

### 3.13 `csharp-resource-management-disposal`
- **Scope:** deterministic cleanup.
- **Core topics:** `IDisposable` pattern (when to implement; sealed class simple form; finalizers rarely); `using` statements/declarations; `IAsyncDisposable` and `await using`; ownership rules (who disposes injected dependencies — DI container disposes what it creates); disposing `HttpClient` guidance (use `IHttpClientFactory`/long-lived instances); `CancellationTokenSource` and `Timer` disposal; `SafeHandle`; unmanaged memory; disposal in the presence of exceptions; events and unsubscription; analyzers (CA2000, CA2213, CA1816).
- **Pitfalls:** disposing shared instances; forgetting `await using`; finalizer without need; use-after-dispose; `HttpClient` per request; DI-registered transient disposables captured by singletons.

### 3.14 `csharp-reflection-source-generators-aot`
- **Scope:** metadata-driven code and compile-time generation, with trimming/AOT awareness.
- **Core topics:** reflection costs and alternatives (caching delegates, expression trees, compiled accessors); attributes; source generators (incremental generators; built-in ones: `GeneratedRegex`, `LoggerMessage`, `JsonSerializerContext`, `LibraryImport`, config binding, minimal API generators); writing a generator (when it is worth it, testing, analyzers); Native AOT and trimming constraints (`[RequiresUnreferencedCode]`, `[DynamicallyAccessedMembers]`, trim warnings, root descriptors); AOT-friendly patterns for DI, serialization, ORMs (EF Core status — verify); `dynamic` and `Reflection.Emit` caveats; `InterceptsLocation` (advanced — verify status).
- **Decision guide:** reflection vs. source generator vs. manual code; AOT adoption criteria.
- **Pitfalls:** hidden reflection breaking under trimming; generators with non-incremental performance; reliance on runtime type discovery in AOT targets.

### 3.15 `csharp-code-style-naming-analyzers`
- **Scope:** consistent, enforceable style.
- **Core topics:** Microsoft naming and design guidelines (PascalCase/camelCase, `I` prefix, `Async` suffix, private field conventions — document the common `_camelCase` choice and alternatives); `.editorconfig` structure and severity; Roslyn analyzers (built-in .NET analyzers, `AnalysisLevel`, `AnalysisMode`, `EnforceCodeStyleInBuild`, `TreatWarningsAsErrors` strategies); third-party analyzers (StyleCop, Roslynator, Meziantou, SonarAnalyzer — compare, verify status); `dotnet format`; formatting vs. semantics; XML docs and when to write them; comments (why, not what); file organization (one type per file, namespaces matching folders); `Directory.Build.props` shared settings; `GlobalSuppressions` discipline.
- **Pitfalls:** style debates replacing substance; analyzers disabled wholesale; inconsistent rules across projects; noisy suppression.

### 3.16 `csharp-api-design-public-surface`
- **Scope:** designing public APIs for libraries and shared code (HTTP contracts live in `dotnet-arch-api-design`).
- **Core topics:** minimal public surface; `internal` by default; `sealed`; parameter design (avoid bool flags, options objects, optional parameters caveats with binary compatibility); return types (collections, `Task`, no `null` collections); overload design; async API conventions with `CancellationToken` last; exceptions as contract; nullability annotations as contract; versioning and binary/source compatibility (`PublicApiAnalyzers`, `Microsoft.CodeAnalysis.PublicApiAnalyzers`, package validation); `[Obsolete]` with diagnostic IDs; extension points (interfaces vs. virtual); builder/options patterns; XML docs; deprecation policy; Framework Design Guidelines principles.
- **Pitfalls:** exposing mutable collections/concrete types; breaking changes by adding interface members; constructor explosion; optional parameter default changes; leaking third-party types.

### 3.17 `csharp-logging-and-diagnostics-in-code`
- **Scope:** writing log statements and diagnostic code correctly (architecture-level telemetry design is elsewhere).
- **Core topics:** `ILogger<T>` and message templates (no string interpolation); log levels; `LoggerMessage` source generation; scopes; exceptions in logs (pass the exception object); sensitive data and PII; event IDs; `Debug`/`Trace`, `Debug.Assert`, `Conditional` attributes; `Activity`/`Meter` basics at call sites (link arch observability); avoiding logging in hot loops; `IsEnabled` checks.
- **Pitfalls:** interpolated templates defeating structured logging; logging secrets; logging and rethrowing; high-cardinality values in messages.

### 3.18 `csharp-serialization-json`
- **Scope:** `System.Text.Json` and serialization decisions.
- **Core topics:** defaults and options (`JsonSerializerOptions` reuse and caching, web defaults); naming policies; converters; polymorphism (`JsonDerivedType`); records and `required`/`init`; nullable handling; enums as strings; `DateOnly`/`TimeProvider`-related formats; source generation (`JsonSerializerContext`) for AOT/perf; streaming (`Utf8JsonReader`/`Writer`, `DeserializeAsyncEnumerable`); security (untrusted input, depth/size limits, no type-name handling); versioning and compatibility; Newtonsoft.Json vs. `System.Text.Json` (migration notes); protobuf/MessagePack alternatives (Gravell's protobuf-net) with criteria.
- **Pitfalls:** new `JsonSerializerOptions` per call; serializing entities with cycles; silent property-name mismatches; polymorphic deserialization vulnerabilities (Newtonsoft `TypeNameHandling`).

### 3.19 `csharp-io-files-streams-http`
- **Scope:** I/O fundamentals in code.
- **Core topics:** async file I/O (`File.*Async`, `FileOptions.Asynchronous`); streams and buffering; `Path` APIs and path traversal safety; `System.IO.Pipelines` overview; `HttpClient` usage and lifetime basics (link resilience/web for factory and policies); streaming responses (`ResponseHeadersRead`); file system abstractions for testing (`System.IO.Abstractions`, `TimeProvider` analog); temp files and cleanup; cross-platform concerns (path separators, case sensitivity, line endings); large file handling; compression.
- **Pitfalls:** loading large files into memory; path concatenation vulnerabilities; not disposing streams; sync I/O on request threads.

### 3.20 `csharp-refactoring-and-code-smells`
- **Scope:** (canonical owner decided in registry; shared with pattern area) safe, incremental refactoring and recognizing smells in C#.
- **Core topics:** refactoring with tests as a safety net; characterization tests for legacy code; smells (long methods, primitive obsession, feature envy, shotgun surgery, large classes, flag arguments, deep nesting, temporal coupling, data clumps); techniques (extract method, introduce parameter object, replace conditional with polymorphism/strategy, replace primitive with value object, tell-don't-ask, guard clauses, early return, introduce factory, move behavior to the data); IDE/analyzer-assisted refactorings; preserving behavior; small steps and commits; when not to refactor.
- **Voices:** Zoran Horvat (refactoring toward OO/functional designs), Martin Fowler, Jimmy Bogard; verify attributions.
- **Pitfalls:** refactoring without tests; mixing refactoring and behavior change; premature abstraction.

### 3.21 `csharp-legacy-and-version-compat`
- **Scope:** working with older C#/.NET targets and bridging to modern code.
- **Core topics:** .NET Framework 4.x constraints; multi-targeting (`netstandard2.0`, `net8.0`, `net10.0`); polyfills (`PolySharp`, `Nullable` attributes, `IsExternalInit`); language features unavailable on old runtimes; deciding the target framework for libraries; breaking-change documentation and compatibility analyzers; `System.Data.SqlClient` → `Microsoft.Data.SqlClient`; `Newtonsoft` interop; `async` in legacy ASP.NET (synchronization context pitfalls); incremental modernization steps (link upgrade/migration skill and `legacy-modernization` bundle).
- **Pitfalls:** leaking new APIs into old targets; polyfill conflicts; assuming behavior parity across runtimes.

---

## 4. Cross-Cutting Content Requirements for Every Language Skill

- **Version table:** minimum C#/.NET version for each feature or API mentioned, with the older equivalent.
- **Good/bad examples:** at least one of each, compilable, with the reason noted.
- **Semantics note:** what the compiler/runtime actually does for the construct.
- **Performance note:** relative cost and when it matters; how to measure.
- **Testability note:** how to test code written this way.
- **Analyzer pointers:** relevant diagnostic IDs (CA/IDE/CS/CSxxxx) so an agent can enforce the guidance — verify IDs.
- **Security note:** where the construct has security implications (culture, regex, serialization, path handling, unsafe).
- **AOT/trimming note:** compatibility where relevant.

---

## 5. Contested Topics in the Language Area (document all sides)

| Topic | Positions to represent | Deciding criteria |
|---|---|---|
| Exceptions vs. `Result<T>` | Idiomatic exceptions vs. functional error values | Failure expectedness, layer, team conventions |
| `ConfigureAwait(false)` | Always in libraries vs. not needed in ASP.NET Core | Project type, synchronization context |
| `var` usage | Everywhere vs. only when type is obvious | Readability, team style |
| `async` elision | Return the task directly vs. always `await` | Exception/stack/`using` semantics |
| Records for domain entities | Good value types vs. wrong for identity-based entities | Identity vs. value semantics |
| Primary constructors | Concise vs. hidden mutable capture | Team preference, analyzers |
| LINQ vs. loops | Expressiveness vs. performance/allocation | Hot path vs. general code |
| Struct vs. class | Allocation savings vs. copy/boxing costs | Size, lifetime, measurements |
| `null` vs. Option/Maybe types | Native NRT vs. functional wrappers | Interop, team familiarity |
| Underscore-prefixed private fields | Convention vs. `this.` style | Team/`.editorconfig` |
| Noda Time vs. built-ins | Correctness richness vs. dependency | Time-zone complexity |
| `ValueTask` everywhere | Fewer allocations vs. misuse risk | Measured need, API surface |
| Static abstract/generic math use in app code | Elegance vs. complexity | Library vs. application code |
| Public API with interfaces vs. concrete/sealed classes | Mockability vs. simplicity | Extension needs, testing approach |
| Warnings as errors | Quality gate vs. friction | Team maturity, CI setup |

---

## 6. Sources to Research (starting points)

- **Official:** Microsoft Learn (C# language reference, "What's new in C#" per version, .NET fundamentals, Framework Design Guidelines, code analysis rules CAxxxx/IDExxxx), `dotnet/csharplang` proposals and LDM notes, `dotnet/runtime` docs and issues, .NET blog (performance, language releases), .NET breaking changes docs, AsyncGuidance by David Fowler (GitHub).
- **Community (verify attribution before using names):**
  - Jon Skeet — language semantics, *C# in Depth*, Noda Time, Edulinq, API design, Stack Overflow answers.
  - Stephen Cleary — async/await, concurrency, blog and *Concurrency in C# Cookbook*.
  - Marc Gravell — performance, spans, serialization, Dapper/Redis, Pipelines.
  - Zoran Horvat — functional and object-oriented design in C#, refactoring, value objects.
  - Stephen Toub — annual "Performance Improvements in .NET", async internals.
  - Nick Chapsas, Andrew Lock, Mads Torgersen, Bill Wagner, Joe Albahari (*C# in a Nutshell*, *Threading in C#*), Adam Sitnik, Milan Jovanović, Scott Hanselman, Tim Corey (approachable fundamentals).
- **Books:** *C# in Depth* (Skeet), *C# in a Nutshell* (Albahari), *Concurrency in C# Cookbook* (Cleary), *Framework Design Guidelines*, *Pro .NET Memory Management* (Konrad Kokosa), *Effective C#* (Wagner).

---

## 7. Authoring Order for the Language Area

1. `modern-features` → `nullable-reference-types` → `code-style-naming-analyzers`
2. `error-handling` → `types-immutability-value-semantics` → `collections-equality-hashing`
3. `async-await` → `resource-management-disposal` → `concurrency-synchronization`
4. `linq` → `strings-text-globalization` → `dates-and-time`
5. `generics-delegates-events` → `api-design-public-surface` → `logging-and-diagnostics-in-code`
6. `serialization-json` → `io-files-streams-http`
7. `memory-performance` → `reflection-source-generators-aot`
8. `refactoring-and-code-smells` → `legacy-and-version-compat`

---

## 8. Bundle Mapping for Language Skills

(Names must resolve against the registry.)

| Bundle | Language skills included |
|---|---|
| web-api-starter | modern-features, nullable-reference-types, error-handling, async-await, serialization-json |
| async-and-concurrency | async-await, concurrency-synchronization, resource-management-disposal, error-handling |
| high-performance-dotnet | memory-performance, collections-equality-hashing, strings-text-globalization, linq, reflection-source-generators-aot |
| code-review-pass | code-style-naming-analyzers, error-handling, async-await, nullable-reference-types, resource-management-disposal |
| legacy-modernization | legacy-and-version-compat, modern-features, nullable-reference-types, refactoring-and-code-smells |
| beginner-path | modern-features, types-immutability-value-semantics, collections-equality-hashing, linq, async-await (intro), code-style-naming-analyzers |
| domain-modeling-ddd | types-immutability-value-semantics, error-handling, dates-and-time |
| testing-foundation | dates-and-time (`TimeProvider`), async-await (testing), error-handling |
| cloud-native-deploy | logging-and-diagnostics-in-code, serialization-json |

---

## 9. Router Keywords (seed list)

`C#`, `record`, `pattern matching`, `switch expression`, `primary constructor`, `collection expression`, `required`, `init`, `nullable`, `NRT`, `null reference`, `CS8602`, `struct`, `readonly struct`, `immutable`, `value object`, `exception`, `Result pattern`, `try/catch`, `guard clause`, `async`, `await`, `Task`, `ValueTask`, `deadlock`, `.Result`, `ConfigureAwait`, `CancellationToken`, `IAsyncEnumerable`, `Channel`, `lock`, `SemaphoreSlim`, `Interlocked`, `ConcurrentDictionary`, `thread safety`, `LINQ`, `deferred execution`, `IEnumerable`, `Dictionary`, `HashSet`, `FrozenDictionary`, `GetHashCode`, `IEquatable`, `StringBuilder`, `culture`, `Regex`, `GeneratedRegex`, `encoding`, `DateTime`, `DateTimeOffset`, `TimeProvider`, `time zone`, `NodaTime`, `Span`, `Memory`, `ArrayPool`, `allocation`, `GC`, `BenchmarkDotNet`, `generic`, `delegate`, `event`, `IDisposable`, `using`, `reflection`, `source generator`, `Native AOT`, `trimming`, `editorconfig`, `analyzer`, `naming convention`, `public API`, `breaking change`, `ILogger`, `LoggerMessage`, `System.Text.Json`, `JsonSerializerContext`, `Stream`, `File`, `refactor`, `code smell`, `netstandard`, `.NET Framework`, `LangVersion`.

---

## 10. Overlap Ownership Map (avoid duplicate content)

| Topic | Canonical owner | Pointer from |
|---|---|---|
| LINQ to Entities / query translation | `dotnet-data-efcore-querying` | `csharp-linq` |
| `ILogger` usage in code | `csharp-logging-and-diagnostics-in-code` | web/arch observability |
| Telemetry design, OpenTelemetry | `dotnet-arch-observability` | logging-in-code |
| Background services and queues | `dotnet-arch-background-processing` | async-await, concurrency |
| HTTP API contract design | `dotnet-arch-api-design` | csharp-api-design-public-surface |
| `HttpClient` factory/resilience | resilience/web skills | io-files-streams-http |
| Result-to-HTTP mapping | `dotnet-arch-api-design` | error-handling |
| DI, configuration, options | pattern/web skills | resource-management-disposal |
| Refactoring and smells | single owner chosen in registry (language or pattern) | the other area |
| Benchmarking methodology | testing-area benchmarking skill | memory-performance |
| Value objects (tactical DDD) | pattern-area DDD skills | types-immutability-value-semantics |
| Time in databases | data skills | dates-and-time |
| Upgrade/migration process | ops upgrade skill | legacy-and-version-compat |

---

## 11. Acceptance Checklist (Language Area)

- [ ] Each skill has frontmatter, scope, decision guide, pitfalls, examples, checklist, sources.
- [ ] Every feature or API cites its minimum C#/.NET version, and new-feature claims (C# 13/14, .NET 9/10) are verified against current docs and dated.
- [ ] Contested topics in §5 each appear in at least one skill's decision guide, with criteria rather than a verdict.
- [ ] Examples compile conceptually on the target version; good and bad pairs included.
- [ ] Analyzer/diagnostic IDs are verified before being cited.
- [ ] Security-relevant constructs (regex, serialization, culture, paths, unsafe) carry a security note.
- [ ] Performance advice states when it matters and how to measure it.
- [ ] Overlap ownership (§10) is reflected in the registry; no duplicated guidance.
- [ ] Router keywords and registry metadata supplied for every skill.
