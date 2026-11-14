---
name: python-data-processing
description: Use when transforming, cleaning, and analyzing structured datasets. Covers pandas/polars workflows, cleaning strategy, joins and aggregation, notebook-based project layout. Not for numerical algorithms and array computing (see python-scientific-computing), streaming pipelines (see python-background-jobs).
---

# Python Data Processing

## Scope
In: pandas/polars tabular workflows, cleaning strategy, joins and aggregation, notebook-based project layout.
Out (see other skills): numerical algorithms and array computing → python-scientific-computing; streaming/queued pipelines → python-background-jobs; file-format quirks → python-data-serialization; model feature pipelines → python-machine-learning-integration.

## Workflow
1. **Pick the engine.** Polars is the default for new work: lazy frames, explicit schemas, larger-than-memory. Use pandas when the ecosystem demands it (plotting, sklearn interop, legacy code). Don't mix inside a pipeline — cross over once at a declared boundary (`.to_pandas()`).
2. **Shape the pipeline raw → staging → analysis.** Every step is a pure `df -> df` function; raw data is read-only and versioned; record a small manifest per run (source, row counts, retrieved date).
3. **Declare dtypes at read time** (`schema_overrides=` / `dtype=`), never infer-then-convert. Then apply the cleaning order: null policy per column → dedupe (key + tiebreaker) → outlier policy. **Every step logs rows in/out** — silent drops are forbidden.
4. **Make joins safe** (snippet below): assert key uniqueness on the expected-one side before joining; state the join type and why; mismatched key dtypes across frames is an error, not a warning.
5. **Aggregate with named aggregations** (split-apply-combine). No `apply(axis=1)` row loops in new code — vectorize, or hand the kernel to python-scientific-computing. Round only at output time.
6. **Notebooks are for exploration only.** Production logic lives in imported `.py` modules; the notebook calls them. Layout: `notebooks/` with numbered files and a README; parameters in a single config cell; paths from settings (see python-configuration-management); outputs exported deterministically.
7. **Verify**: re-running the pipeline from raw on a small fixture yields byte-identical output (hash-compare), and the cleaning log shows every row-count delta explained.

## Cleaning checklist (ordered, logged)
```python
def clean(raw: pl.DataFrame) -> pl.DataFrame:
    df = raw.cast(SCHEMA)                       # 1. dtypes at the edge
    df = df.drop_nulls(subset=["id"])           # 2. per-column null policy…
    log.info("nulls: %d -> %d", len(raw), len(df))
    df = df.unique(subset=["id"], keep="last")  # 3. dedupe key + tiebreaker
    log.info("dedupe: %d -> %d", *_counts)
    return df                                    # 4. outliers, logged likewise
```

## Join safety
```python
assert orders.join_keys("customer_id").is_unique or fanout_expected
merged = orders.join(customers, on="customer_id", how="left")  # left: orders is the spine
```

## Named aggregation
```python
summary = (merged.group_by("region")
    .agg(pl.col("amount").sum().alias("revenue"),
         pl.col("order_id").n_unique().alias("orders"))
    .sort("revenue", descending=True))        # named outputs survive downstream renames
```

## Notebook layout
```
notebooks/
  README.md          # what each notebook answers
  01_explore_sales.py-as-module + 01_explore_sales.ipynb (calls it)
src/pipeline/        # all reusable logic — notebooks import, never duplicate
```

## Rules
- Raw data is never mutated; outputs go to a new path with the run manifest.
- No `dropna()` without a stated per-column policy and logged row delta.
- Every join asserts key uniqueness or documents the intended fan-out.
- No `apply(axis=1)` / row loops in new code.
- Notebooks contain no reusable logic — only calls into `src/` modules.

## Done when
- Pipeline re-run on the fixture reproduces identical output (hash recorded).
- Cleaning log accounts for every row-count change; dtypes declared at read.
- All joins carry uniqueness assertions or documented fan-out.
- Notebooks import production modules; `notebooks/README.md` maps notebook → question.
