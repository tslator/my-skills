---
name: python-language-practices
description: Use when writing or reviewing Python code for idiomatic style. Covers idioms and comprehensions, the data model, and stdlib utilities with named subtopics for date/time, decimal, text/encoding, and itertools/functools. Not for module/package boundaries (see python-code-organization), type hints (see python-type-annotations), pattern-level design (see python-design-patterns), or MicroPython runtime compatibility (see python-micropython).
---

# Python Language Practices

## Scope
In: idiomatic in-module style, comprehensions, data model dunders, date/time, decimal, text/encoding, itertools/functools.
Out (see other skills): module boundaries and public API surface → python-code-organization; type hints → python-type-annotations; structural patterns → python-design-patterns; MicroPython release/runtime compatibility → python-micropython.

## Workflow
1. **Confirm the runtime.** For MicroPython device code, route compatibility,
   allocation and supported modules to python-micropython before applying
   CPython idioms. For normal CPython, continue below.
2. **Search the stdlib before writing a helper.** Most hand-rolled utilities (dedupe-with-order, flatten, counters, temp files, env parsing) already exist in `itertools`, `collections`, `functools`, `tempfile`, `os.path`/`pathlib`.
3. **Comprehensions:** use for simple one-expression transforms; switch to an explicit loop when nesting exceeds one `for` + one `if`, when the body has side effects, or when it no longer reads as a sentence.
4. **Data model:** default to `dataclass(frozen=True)` for value objects; keep `__eq__`/`__hash__` consistent (mutating a hashable is a bug); implement `__repr__` for debugging value types; reach for `__slots__` only with measured memory pressure.
5. **Date/time:** store and compute in aware UTC; localize only at display boundaries with `zoneinfo` (see rules below).
6. **Decimal:** money and exact decimals use `Decimal` built from `str`, quantized at the edges (see rules below).
7. **Text/encoding:** every text I/O call names its encoding; normalize user-facing text to NFC.
8. **itertools/functools:** reach for the table below before writing loop scaffolding.
9. **Verify**: run the review checklist in Rules against the diff — each item is grep-checkable.

## Date and time
- `datetime.now(UTC)` / `datetime.now(timezone.utc)` — never naive `datetime.now()`.
- Parse with explicit formats (`datetime.strptime` or `fromisoformat`); `dateutil` only for genuinely free-form input.
- Store UTC, convert with `ZoneInfo("Europe/Berlin")` at the display edge; never persist local times.
- Use `time.monotonic()` for durations, `perf_counter` for benchmarking — never wall-clock subtraction.

## Decimal
```python
from decimal import Decimal
price = Decimal("19.99")            # from str — never Decimal(19.99)
total = (qty * price).quantize(Decimal("0.01"))
```
Never mix `float` and `Decimal` in one calculation; convert at the boundary and quantize once.

## Text and encoding
- `open(path, encoding="utf-8")` — always explicit; `Path.read_text(encoding="utf-8")` likewise.
- Normalize user input: `unicodedata.normalize("NFC", s)` before storing or comparing.
- Case-fold for matching (`s.casefold()`), not `.lower()`.
- `csv`/`json` stdlib modules handle encoding only if you pass text opened with it — pass `newline=""` to `csv` readers.

## High-value stdlib tools
| Need | Use |
|---|---|
| Lazy transforms / chunking | `itertools.islice`, `batched`, `chain`, `groupby` (sort first) |
| Counters / grouping / dedupe | `collections.Counter`, `defaultdict`, `dict.fromkeys` |
| Memoize a pure function | `functools.cache` (bounded: `lru_cache(maxsize=...)`) |
| Dispatch on first-arg type | `functools.singledispatch` |
| Compose small callables | `functools.partial` |
| Total ordering with few fields | `dataclass(order=True)` or `functools.total_ordering` |

## Rules
- Never call naive `datetime.now()`/`date.today()` in new code; require an aware UTC value or inject the clock.
- Never construct `Decimal` from a float literal or float variable.
- Never open text files without an explicit `encoding`.
- Comprehensions contain at most one `for` and one `if` clause; otherwise use a loop.
- No hand-rolled helpers that duplicate a stdlib equivalent named in the table above.
- Mutable objects are never class-level attributes or default arguments.

## Done when
- Grep finds no naive `datetime.now()`, no `Decimal(<float>)`, no `open(` without `encoding=` in changed files.
- No comprehension in the diff nests more than one `for`/`if`.
- Every new value type is a `dataclass` (or documents why not) with consistent `__eq__`/`__hash__`.
- No new utility duplicates a listed stdlib tool.
