---
name: python-scientific-computing
description: Use when implementing numerical algorithms and scientific workflows. Covers numpy array idioms, scipy usage, vectorization, reproducibility, unit handling. Not for tabular cleaning and analysis (see python-data-processing), model inference integration (see python-machine-learning-integration), C-level extensions (out of scope for v1).
---

# Python Scientific Computing

## Scope
In: numpy array idioms, scipy usage, vectorization strategy, numerical hygiene, reproducibility, unit handling.
Out (see other skills): tabular cleaning/analysis → python-data-processing; model serving and feature pipelines → python-machine-learning-integration; general profiling → python-performance-optimization; C extensions are out of scope for v1.

## Workflow
1. **Arrays: declare dtype at creation** (`dtype=np.float64`) — silent float32/float64 mixing is a precision-bug factory. Know views vs copies (slice/`ravel` view, `flatten` copies; assignment into a slice writes through). Never grow arrays in a loop — preallocate with `np.empty` or collect in lists and convert once.
2. **Vectorize before parallelizing.** The ladder: array ops and broadcasting → boolean masks → `np.einsum` for contractions → scipy. `np.vectorize` is convenience, not speed; when vectorization truly fails, JIT (numba-style) or profile (see python-performance-optimization).
3. **scipy before hand-rolling:** integrate, optimize, interpolate, sparse, spatial, stats — battle-tested implementations beat clever loops. Read the returned `res.success`/status; never ignore it.
4. **Numerical hygiene:** floats are never compared with `==` — `np.allclose`/`math.isclose` with a stated tolerance and reason. Watch overflow/cancellation (log-sum-exp for log-sums). Document float32-vs-float64 choices where they save memory.
5. **Reproducibility is structural:** all randomness from `np.random.Generator` instances (`rng = np.random.default_rng(seed)`) — never the legacy global `np.random.*`. Record seed, package versions (lockfile — see python-dependency-management), and input hashes into the run's output directory. Same inputs + seed ⇒ bit-identical results, asserted by test.
6. **Units at the boundary:** physical quantities carry units — `pint` for rigor, or a strict naming convention (`t_s`, `v_m_s`, `p_pa`) as the lightweight contract. Conversions happen once at the edge; bare `value: float` crossing modules is rejected in review.
7. **Larger-than-RAM:** `np.memmap`, `h5py`, or zarr with explicit chunk sizes (tabular data → python-data-processing).
8. **Verify**: known-answer tests against analytic/published values with explicit tolerances; shape-algebra property tests; conservation invariants (sums, norms); determinism test reruns with the recorded seed and compares hashes.

## Reproducible run pattern
```python
def run(cfg: Config) -> Run:
    rng = np.random.default_rng(cfg.seed)              # instance RNG, never globals
    out = results_dir(cfg)                            # records seed, versions, input hashes
    ...
```

## Float-tolerant known-answer test
```python
def test_orbit_matches_analytic():
    got = simulate_orbit(period_s=1.0, steps=10_000)
    assert np.allclose(got.radius_m, ANALYTIC_R, rtol=1e-9, atol=1e-6)  # tolerance justified in PR
```

## Unit convention (lightweight)
```python
def drag(v_m_s: float, rho_kg_m3: float = 1.225) -> float: ...   # returns newtons
```

## Vectorization step
```python
# loop → mask + broadcasting (same result, ~100× on real arrays)
out = np.empty_like(speeds_m_s)
for i in range(len(speeds_m_s)):                       # before
    out[i] = 0.5 * 1.2 * 0.7 * speeds_m_s[i] ** 2
out = 0.5 * 1.2 * 0.7 * speeds_m_s ** 2                # after
```

## Rules
- No legacy global `np.random.*` — Generator instances only, seed recorded per run.
- No `==` on floats; tolerances are stated, not defaulted blindly.
- dtype declared at array creation; no array growth inside loops.
- scipy (or a cited algorithm) before hand-rolled numerics; solver status checked.
- Units carried or name-encoded at every module boundary.

## Done when
- Known-answer, shape-algebra, and determinism tests pass with stated tolerances.
- Grep shows no global RNG calls; run metadata (seed, versions, hashes) is emitted.
- Unit convention applied on public function signatures.
- Every solver call checks its success/status return.
