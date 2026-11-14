---
name: python-resource-management
description: Use when managing files, connections, locks, and other resources safely. Covers context managers, contextlib, closing semantics, async resources, atexit. Not for external file/object lifecycle (see python-file-and-object-storage), database connection pooling (see python-relational-database-access).
---

# Python Resource Management

## Scope
In: context managers and contextlib, closing/release semantics, open/close ownership, async resources, process-level cleanup (temp files, atexit).
Out (see other skills): external object lifecycle (S3 etc.) → python-file-and-object-storage; DB connection pooling → python-relational-database-access; failure-handling policy → python-error-handling; service shutdown wiring → python-deployment.

## Workflow
1. **Assign one owner per resource.** The owner opens and closes it; a borrower never closes. Encode ownership in the API: a function that *creates* the resource returns a context manager; a function that *borrows* takes an open one as a parameter.
2. **Prefer existing context managers** — `with open(...)`, `with httpx.Client() as client:` — over any manual `try/finally` close.
3. **For ad-hoc setup/teardown use contextlib** (table below): `@contextmanager` with `yield` inside `try/finally` is the default custom form; class-based CMs only when the resource has multiple entry points or reentrant semantics.
4. **N dynamic resources → `contextlib.ExitStack`** — build the stack in a loop, and it unwinds in reverse on any exit path.
5. **Async resources**: `async with` everywhere; `AsyncExitStack` for dynamic sets; `contextlib.aclosing()` for async generators; never call blocking `.close()` inside a coroutine — use the async variant or `asyncio.to_thread`.
6. **Process-level cleanup**: `tempfile.TemporaryDirectory`/`NamedTemporaryFile` instead of hand-built tmp paths; `atexit` only for module-level last-resort cleanup — real shutdown and signal handling belong to python-deployment.
7. **Verify**: run tests with `-W error::ResourceWarning`; inject a `raise` inside each `with` body and confirm the resource is still released.

## Ownership patterns
```python
@contextmanager
def open_report(path: Path) -> Iterator[Report]:
    report = Report(path)          # creator owns
    try:
        yield report
    finally:
        report.close()

def summarize(report: Report) -> Summary: ...   # borrower: never closes
```

## contextlib tool selection
| Situation | Tool |
|---|---|
| One setup/teardown pair | `@contextmanager` + try/finally |
| Object has `.close()` but no CM protocol | `contextlib.closing(obj)` |
| Resource count known only at runtime | `ExitStack.enter_context` in a loop |
| Async generator must finalize | `aclosing(agen)` |
| Two named exceptions may be ignored | `suppress(E1, E2)` — exact classes only |

## Dynamic-count example
```python
from contextlib import ExitStack

def merge(paths: list[Path]) -> Merged:
    with ExitStack() as stack:
        files = [stack.enter_context(p.open()) for p in paths]
        return Merged(files)        # all closed on every exit path
```

## Rules
- No `open()` outside a `with` statement in new code; no manual `.close()` when a context-manager form exists.
- A borrowed resource is never closed by the borrower; if it must be, the API is wrong — return ownership instead.
- Never use `__del__` or finalizers for resource cleanup; they are not guaranteed to run.
- `suppress()` names the exact exceptions it tolerates — `suppress(Exception)` is a swallow (see python-error-handling).
- Every public function that creates a file, connection, or lock returns a context manager or takes an open one.

## Done when
- Grep finds no bare `open(` and no `.close()` outside context managers in changed code.
- The suite passes with `-W error::ResourceWarning`.
- Resource-creating functions return context managers; borrowers take them as parameters.
- Dynamic-count cases use `ExitStack`/`AsyncExitStack`; temp paths come from `tempfile`.
