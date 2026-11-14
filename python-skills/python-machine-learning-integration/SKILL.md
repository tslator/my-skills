---
name: python-machine-learning-integration
description: Use when preparing data, using models, and integrating inference into applications. Covers train/serve parity, model loading and versioning, batch vs online inference, feature pipelines. Not for tabular analysis (see python-data-processing), numerical algorithm implementation (see python-scientific-computing), model training internals (out of scope for v1).
---

# Python Machine Learning Integration

## Scope
In: shared feature pipelines, train/serve parity assurance, model artifact versioning and loading, online vs batch inference integration, inference monitoring basics.
Out (see other skills): exploratory tabular work → python-data-processing; numerical kernels → python-scientific-computing; training internals are out of scope for v1; batch scheduling mechanics → python-background-jobs; serving endpoint contracts → python-api-development.

## Workflow
1. **One feature pipeline, two runtimes.** Feature computation lives in a single shared library imported by training and serving. Re-implementing features per runtime is *the* parity-bug factory. Features are pure functions of (raw input, reference data); train-vs-serve differences are explicit arguments, never forked code.
2. **Prove parity.** Maintain golden vectors: fixed inputs for which training-side and serving-side code must produce equal feature vectors and predictions (bit-identical or stated tolerance), run in CI. Pin the ML library to the same version on both sides (see python-dependency-management); prefer framework-native formats (ONNX, joblib with version metadata); unpickle only models you produced (see python-data-serialization).
3. **Models are immutable versioned releases.** Each artifact ships with a manifest: training-data hash, feature-pipeline version, library versions, offline metrics, owner. The registry is append-only object storage (see python-file-and-object-storage); deploys move aliases (`prod`, `staging`) — released artifacts are never overwritten. Rollback = move the alias back.
4. **Load once, fail fast.** Load the model at process start (warmup request if lazy), memory-map where supported. Load failure is startup failure — never a silent fallback to an unversioned model.
5. **Online inference is budgeted:** measure p99, enforce a timeout, and define the explicit degraded path (default prediction or last-good cached model). The request path never trains and never writes feature stores. Log/return the model version with every prediction.
6. **Batch inference** runs as jobs (see python-background-jobs): chunked input, checkpointed progress, idempotent result writes. A backfill is the same pipeline with a different source.
7. **Monitor what you serve:** feature null-rate, prediction distribution vs training baseline, drift indicators; alert on shift. Shadow-deploy (score, don't serve) before any cutover.
8. **Verify**: golden-vector parity test green in CI; endpoint contract test returns the model version; rollback drill executed on staging.

## Parity golden-vector test
```python
@pytest.mark.parametrize("case", load_cases("golden/churn.jsonl"))
def test_feature_parity(case):
    assert features.serve(case.raw) == features.train(case.raw, as_of=case.as_of)
```

## Model manifest (ships with every artifact)
```json
{"model": "churn", "version": "2026-11-02-a", "feature_lib": "1.4.2",
 "train_data_hash": "sha256:…", "sklearn": "1.6.1", "auc": 0.83, "owner": "growth-ml"}
```

## Online vs batch
| Need | Pattern |
|---|---|
| Per-request decision, latency budget | online: warm model, timeout, fallback |
| Overnight/large rescoring, backfill | batch job, chunked + checkpointed |

## Online path (budgeted, degradable)
```python
MODEL = load_model(alias="prod")                 # at import: fail-fast startup

def predict(features: Features) -> Prediction:
    try:
        return with_timeout(MODEL, features, budget_ms=80)   # measured p99 + headroom
    except (TimeoutError, ModelError):
        metrics.incr("predict.fallback")
        return DEFAULT_PREDICTION                # explicit, logged, alertable
```

## Rules
- Features exist in exactly one shared module — no per-runtime re-implementations.
- No released artifact without a manifest; no overwriting released artifacts, aliases move.
- Serving never trains, mutates features, or silently swaps models.
- Prediction path: timeout + explicit fallback; model version logged on every call.
- New models shadow-run before serving traffic.

## Done when
- Golden-vector parity test passes in CI for every deployed model.
- Every released model has a manifest; alias deploy + rollback drill demonstrated.
- p99 within budget with the fallback path tested; model version observable per request.
- Drift/null-rate monitors live with alert thresholds against the training baseline.
