---
name: cpp-error-handling
description: Use when choosing between exceptions, error codes, and result types and defining failure contracts in C++. Covers exception-safety guarantees, std::error_code and errno boundaries, expected and result patterns, unchecked versus checked paths, error propagation and context, no-exception policy migration. Not for crash diagnosis (see cpp-debugging-and-profiling), input validation at trust boundaries (see cpp-secure-coding-and-undefined-behavior), failure-recovery testing (see cpp-integration-testing).
---

# C++ Error Handling

## Scope
In: the project-wide failure model (exceptions, error codes, or expected types), per-function exception-safety guarantees, translating `errno` and platform codes into `std::error_code`, adding context while propagating, deciding which paths are checked, and migrating a codebase to or from a no-exception policy.
Out (see other skills): crash post-mortems and core dumps → cpp-debugging-and-profiling; rejecting hostile input → cpp-secure-coding-and-undefined-behavior; exercising recovery paths end to end → cpp-integration-testing; the public error surface of a library → cpp-api-and-library-design; error types inside generic code → cpp-templates-and-concepts.

## Workflow
1. **Pick one failure model per layer**, not per file, using the selection table below. Mixed models are allowed only at boundaries where one row's translation rule applies.
2. **Classify every failing function** as recoverable (caller can act: retry, fallback, report) or unrecoverable (invariant broken, allocation failed). Recoverable → return a value; unrecoverable → throw or terminate; never both for the same condition.
3. **State the guarantee in the interface**: no-throw (`noexcept`), strong (rollback), or basic (no leak, valid state). Write it in the doc comment; the compiler can only check `noexcept`.
4. **Translate OS errors at the source**: capture `errno` immediately into `std::error_code(errno, std::generic_error_category())` or `std::system_category()` in the same statement as the call, then never pass raw `errno` upward.
5. **Add context while propagating, not at the top**: each propagation layer may wrap with what it was attempting ("failed to open config X"), but only the layer that knows the user-facing meaning formats a message.
6. **Mark unchecked paths explicitly**: hot loops and inner parsers may skip checks only when a documented precondition makes failure impossible; write the precondition as an assertion, not a comment.
7. **Migrating to `-fno-exceptions`**: compile with exceptions still enabled, replace throw sites in dependency order (leaves first), keep `noexcept` on every replacement, and flip the flag only when the tree builds and tests pass with `-fno-exceptions` locally.
8. **Verify**: every public function's failure mode is stated in its header, no `errno` appears outside translation points, and the chosen model compiles and tests clean under the project's exception flags.

## Choosing the failure model
| Situation | Model | Why |
|---|---|---|
| Library with a C++ caller, rare failures | exceptions | forces handling, composes with RAII cleanup |
| POSIX/OS API wrappers | `std::error_code` out-parameter or expected | `errno` maps 1:1 to error categories |
| C++23 codebase, frequent recoverable failures | `std::expected<T, E>` | no hidden control flow, composable with `and_then`/`value_or` |
| Pre-C++23 replacement for expected | `std::variant<T, E>` or a hand-rolled `Result` | same contract; do not invent `std::pair<T, bool>` |
| Real-time or embedded inner loop | error codes, `-fno-exceptions` | unwinding cost is unbounded → cpp-real-time-execution |
| Constructor failure | exception, or two-phase `open()` | return values are impossible from constructors |
| Out of memory | throw `std::bad_alloc` or terminate | recovery is rarely honest; decide once, project-wide |

## Exception-safety guarantees
| Guarantee | Contract | Typical use |
|---|---|---|
| no-throw (`noexcept`) | cannot fail; aborts on internal violation | destructors, `swap`, move operations, shutdown paths |
| strong | effect fully applied or fully rolled back, no side effects visible | commit-style operations: `push_back`, transactional updates |
| basic | no leaks, object left in some valid state | default when rollback is too expensive |

- Achieve strong safety with copy-and-swap or a two-phase build-then-commit; never with catch-and-undo by hand.
- Everything a throwing expression can touch after its last mutation must itself be `noexcept`; that is why move operations are `noexcept` by requirement, not style.
- `noexcept` violation is `std::terminate`, not a silent pass: pair each `noexcept` with a test that forces the failing path under a sanitizer build.

## errno and error_code boundaries
```cpp
// Translate at the call site, in one statement.
if (int fd = ::open(path.c_str(), O_RDONLY); fd == -1)
    return std::expected<int, std::error_code>{
        std::unexpect, errno, std::generic_error_category()};

// C++23: E is constructible from (errno, category) via value-initialisation.
// Pre-C++23 equivalent:
return std::unexpected(std::make_error_code(
    static_cast<std::errc>(errno)));  // generic category
```
- `std::errc` values are portable; compare `ec == std::errc::no_such_file_or_directory`, never a raw number.
- `std::system_category()` preserves OS-specific text; `generic_error_category()` normalises across platforms. Pick one per project and note it in the header.
- Win32 `GetLastError()` must be captured before any other API call; wrap it in the same translate-at-source rule.

## Rules
- Never mix exceptions and error codes inside one layer's interface; translate only at the documented boundary rows.
- Never let `errno` cross a function boundary; it is translated or consumed at the call that set it.
- Never leave a destructor able to throw; log-and-continue or `std::nothrow` cleanup, never propagate.
- Never mark a function `noexcept` without a test that drives its worst-case path; the compiler will not warn you.
- Never swallow an error to silence a build: an ignored return value gets `[[nodiscard]]` removed with a written reason, or `(void)` with a comment.
- Prefer `[[nodiscard]]` on every function returning an error-carrying type; make ignoring a result a compile error.
- Prefer throwing by value and catching by `const&`; catch `std::exception` only at the top-level handler that logs and maps to an exit status.
- Under `-fno-exceptions`, keep the `noexcept` annotations and the same error types so the codebase can flip back; the migration is mechanical in either direction.

## Done when
- One document (header comment or docs page) names the failure model per layer and the translation points between them.
- Every public function's header states its guarantee: `noexcept`, strong, or basic, and throws-clauses or expected types match it.
- Grep finds `errno` only inside translation functions; no raw integer error comparisons remain.
- All error-returning functions are `[[nodiscard]]` and the tree compiles warning-free with that attribute.
- If a no-exception policy was adopted, the full build and test suite passes with `-fno-exceptions` (or `/EHs-c-` removed on MSVC) and the flag is recorded in the build files.
