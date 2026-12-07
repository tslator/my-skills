---
name: python-error-handling
description: Use when designing exception taxonomies and failure recovery. Covers exception hierarchies, raise/from chaining, retry and fallback policy, cleanup on failure, crash diagnostics. Not for input/schema validation design (see python-application-security), interactive diagnosis (see python-debugging), resource-safety patterns (see python-resource-management).
---

# Python Error Handling

## Scope
In: exception hierarchy design, raise/from chaining, catch discipline, retry and fallback policy, cleanup on failure, crash diagnostics.
Out (see other skills): input/schema validation design → python-application-security; interactive failure diagnosis → python-debugging; context managers and closing semantics → python-resource-management; log infrastructure and sinks → python-logging-and-observability.

## Workflow
1. **Separate expected from exceptional.** Outcomes a caller routinely branches on (not found, empty result, already exists) are return values or result objects; exceptions are for what the caller cannot handle inline. Never signal routine flow by raising in hot paths.
2. **Design the taxonomy**: one app-wide base (`AppError`), per-domain subclasses, and a user-vs-system split — user errors mean bad input or state (fixable by the caller), system errors mean bug or infrastructure (page someone). Raise the most specific existing class; add a new class only where some caller catches at that granularity.
3. **Always chain:** `raise PricingError(f"quote failed for {sku}") from exc`. The original traceback is diagnostic gold; never discard it, never `raise Exception(...)`.
4. **Catch as narrowly as you can handle.** If you cannot fix, log with context and re-raise — do not convert, downgrade, or swallow. No bare `except:` and no `except Exception: pass`, ever.
5. **Set retry policy per call site** (table below): retry only idempotent operations, only transient classes, exponential backoff with jitter, hard attempt cap. Fallbacks must be explicit, logged, and visibly degraded — a silent fallback is a hidden outage.
6. **Guarantee cleanup on failure** with `try/finally` or context managers (see python-resource-management); partial writes go temp-file + `os.replace`.
7. **Attach crash context, not secrets**: ids, keys, counts in the error message; the top-level handler logs the full chain and maps user errors to messages/exit codes (see python-command-line-applications).
8. **Verify**: inject a failure at a real boundary (kill the DB call, corrupt the payload) and confirm the log shows the full chain, cleanup ran, and no partial state survived.

## Taxonomy skeleton
```python
class AppError(Exception):        # everything app-raised derives from this
    """Base for expected application failures."""

class UserError(AppError): ...    # caller can fix: bad input, bad state
class SystemLevelError(AppError): ...  # ops must fix: infra, invariant violated

class PricingError(UserError): ...
class QuoteUnavailable(SystemLevelError): ...
```

## Retry policy
| Error class | Retry? | Policy |
|---|---|---|
| Timeout, connection reset | yes | exp backoff + jitter, ≤5 attempts |
| 5xx from an idempotent call | yes | same, plus per-call budget |
| 4xx, validation, auth | no | fail fast |
| App `UserError` | no | fail fast |
| Anything unknown | no | re-raise; retry needs a named transient class |

## Chaining and catching
```python
try:
    quote = provider.quote(sku)
except ProviderTimeout as exc:          # narrow: the one thing we can act on
    raise QuoteUnavailable(f"no quote for {sku}") from exc
# unexpected errors propagate untouched — do not add `except Exception` here
```

## Design-time edge-case enumeration
Before building the taxonomy, enumerate the failure situations the system must handle correctly — write them down in the design doc, one line each:
- Boundary crossings: network timeout mid-request, database connection lost, third-party 5xx, disk full, partial file written.
- Domain invalidities: unknown id, expired session, duplicate submission, concurrent edit.
- For each: decide **expected** (return value / result object) vs **exceptional** (error class), and the policy (fail fast, retry, fallback). That decision names the class in the taxonomy and the row in the retry table.
An edge case with no decision is an unhandled crash waiting for production.

## Rules
- Never swallow an exception silently; `except` bodies either handle, annotate-and-re-raise, or log-and-reraise.
- Never `raise X` for a caught `Y` without `from Y`.
- Retries require idempotency — a retry that could double-charge is a bug, not a policy.
- Error messages and logs never contain secrets or PII (see python-application-security).
- Public modules raise their domain errors (or apt stdlib errors like `KeyError`), not raw `Exception`/`RuntimeError`.

## Done when
- Every raise in the diff is a domain or apt stdlib class, chained with `from` where it wraps.
- Grep finds no bare `except`, no `except Exception: pass`, no `raise Exception`.
- Each retry site declares its transient classes, cap, and backoff in code.
- A forced-failure check shows the full exception chain in logs and leaves no partial state.
