---
name: python-data-serialization
description: "Use when reading, writing, and validating data formats such as JSON, CSV, and XML. Covers codecs and format quirks, schema modeling with pydantic/attrs/dataclasses, format versioning. Rule: parsing bytes is serialization; obtaining bytes is storage. Not for file/object lifecycle (see python-file-and-object-storage), HTTP contracts (see python-api-development), settings files (see python-configuration-management)."
---

# Python Data Serialization

## Scope
In: JSON/CSV/XML codecs and format quirks, schema modeling, format versioning and evolution, round-trip assurance.
Out (see other skills): obtaining bytes (files, buckets) → python-file-and-object-storage; HTTP payload contracts → python-api-development; settings files → python-configuration-management; trust-boundary input validation → python-application-security.

## Workflow
1. **Respect the boundary rule: parsing bytes is serialization, obtaining bytes is storage.** Codec functions take `bytes`/`str` plus a schema — they never open files or fetch objects themselves.
2. **Model before you code.** Every payload gets a schema — pydantic by default, attrs/dataclass + explicit validator when the project avoids pydantic. Parse-and-validate is one step (`Model.model_validate_json`), never `json.load` followed by hope.
3. **Pick the format by audience:** JSON for interchange; CSV for tabular handoffs (mind the quirks table); XML only when a standard or legacy partner demands it — and then with `defusedxml`, never stdlib parsers on untrusted input; msgpack/parquet for binary or large data (see python-data-processing).
4. **Handle format quirks explicitly** (table below) — they are the bug reports.
5. **Version everything you write**: a discriminator field (`"schema_version": 1` or a `type` tag) in every record or file header. Readers accept the current and previous version (N-1) or reject with a clear "unsupported version" error; writers emit current only. Changes are additive-optional; renames mean emit-both → deprecate → drop at a major version.
6. **Prove round-trips**: every codec ships a round-trip test (hypothesis for generated values — see python-unit-testing) plus a golden-file fixture from a real-world sample.
7. **Verify**: round-trip and golden tests green; grep shows no raw `json.load`/`csv.reader`/XML parsing outside codec modules.

## Format quirks
| Format | Quirk | Handling |
|---|---|---|
| CSV | newline translation corrupts quoted newlines | open with `newline=""`, explicit dialect |
| CSV | `""` vs missing vs `NaN` ambiguity | declare one None policy per column set |
| CSV | leading zeros / dates mangled by spreadsheet apps | keep ids and dates as strings, document format |
| JSON | non-JSON types (Decimal, datetime) | `default=` handler; datetimes ISO-8601 UTC |
| JSON | non-ASCII escaped to noise | `ensure_ascii=False` |
| XML | XXE / entity bombs | `defusedxml` only; no DTDs |

## Codec pattern
```python
def parse_order(raw: str) -> Order:
    data = json.loads(raw)
    match data.get("schema_version", 1):
        case 1 | 2: return OrderV2.model_validate(data)   # N-1 accepted
        case v: raise UnsupportedVersion(v)

def serialize_order(o: Order) -> str:
    return json.dumps({"schema_version": 2, **o.model_dump(mode="json")},
                      ensure_ascii=False)
```

## Version evolution rules
| Change | Class | Action |
|---|---|---|
| New optional field | additive | bump minor; readers default it |
| Field rename | incompatible | emit both, accept both, drop old at major |
| Semantics change | incompatible | new version tag; converter from old |

## Rules
- No stdlib XML parsing of untrusted input — `defusedxml` only.
- No `pickle`/`eval` as an interchange format, ever.
- Every written format carries a version discriminator; readers handle N-1 or reject explicitly.
- Datetimes in serialized data are ISO-8601 UTC; Decimals are strings.
- CSV is written with `newline=""` and a declared dialect; None policy stated.
- Codec modules are the only place raw format calls appear.

## Done when
- Every format in scope has a schema model, a round-trip test, and a golden-file fixture.
- Written payloads carry a version field; the reader demonstrably accepts the previous version.
- No stdlib XML on untrusted input and no pickle in any code path.
- Codec functions accept `bytes`/`str` only — no file or network access inside them.
