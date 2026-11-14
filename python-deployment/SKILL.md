---
name: python-deployment
description: Use when preparing applications for deployment and runtime environments. Covers process management, containers and Dockerfiles, health checks, runtime configuration contract. Not for release automation (see python-ci-cd), secret rotation policy (see python-application-security), package publishing (see python-packaging-and-distribution).
---

# Python Deployment

## Scope
In: runtime configuration contract, Dockerfiles and containers, process management and sizing, health checks, graceful shutdown, tag-based release/rollback at runtime.
Out (see other skills): pipeline automation → python-ci-cd; secret rotation → python-application-security; PyPI publishing → python-packaging-and-distribution; settings definition → python-configuration-management; OS-script units → python-system-automation.

## Workflow
1. **Honor the runtime contract.** Config arrives only via environment (see python-configuration-management); logs go to stdout/stderr (see python-logging-and-observability); the port comes from env. No host assumptions — no local state outside declared volumes. **One artifact, many environments**: the same image runs dev→prod, only env differs.
2. **Dockerfile discipline:** pinned slim base (`python:3.12-slim`), multi-stage so build tooling never ships, install from the lockfile (`uv sync --frozen` / pip-tools), `COPY` manifests before source for layer caching, `PYTHONUNBUFFERED=1`, non-root `USER`, `.dockerignore` excluding `.git`/tests/caches, OCI labels carrying git revision.
3. **One process type per container.** Web: uvicorn/gunicorn with workers sized from measured per-worker memory and the container budget (start `2×cores+1`, tune from data). Job workers, beat/scheduler, and one-shot jobs are separate deployments (see python-background-jobs).
4. **Two probes, different jobs:** `/healthz` = process alive (no dependency calls — a DB blip must not restart-loop the fleet); `/readyz` = dependencies reachable (DB/broker ping with a short timeout). Liveness uses healthz, traffic routing uses readyz; startup grace = measured worst-case warmup.
5. **Graceful shutdown:** SIGTERM → stop accepting → finish in-flight within a timeout **smaller than** the platform termination grace → close pools/connections (see python-relational-database-access). Workers finish the current job before the deadline.
6. **Release and rollback are tag moves:** images are tagged with the immutable git SHA, never `latest`; deploy swaps the tag, rollback points back — no rebuilds. Migrations run as a discrete step before new-version traffic (see python-orm-and-migrations); smoke-test the new version before full rollout.
7. **Verify**: CI builds the image and smoke-runs it (`/healthz` 200); hadolint + image scan (trivy) gate the build; `docker history` respects a size budget; a `SIGTERM` test proves in-flight requests complete.

## Dockerfile skeleton
```dockerfile
FROM python:3.12-slim AS build
COPY pyproject.toml uv.lock ./
RUN pip install uv && uv export --frozen -o reqs.txt && pip wheel -r reqs.txt -w /wheels
FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
COPY --from=build /wheels /wheels
RUN pip install --no-cache-dir /wheels/* && rm -rf /wheels
COPY app ./app
USER app
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## Probes
```python
@app.get("/healthz", include_in_schema=False)      # liveness: no dependencies
def healthz(): return {"ok": True}

@app.get("/readyz", include_in_schema=False)       # readiness: bounded pings
async def readyz():
    await asyncio.wait_for(ping(db), timeout=1.0)  # fail → drain, not restart
    return {"ok": True}
```

## Process topology
| Process | Sizing signal |
|---|---|
| web (uvicorn workers) | measured per-worker RSS vs container memory |
| job workers | queue depth vs per-job duration |
| scheduler / one-shot | single replica, lock-guarded |

## Rules
- Same image everywhere; config and secrets enter only via environment (see python-application-security).
- No `latest` tags in any environment; images are git-SHA tagged.
- Containers run non-root; installs come from the lockfile.
- Liveness never depends on external services; readiness does.
- Termination grace > in-flight timeout > measured p99 request.

## Done when
- Dockerfile passes hadolint and scan; image smoke test green in CI.
- healthz/readyz wired to the right probes; SIGTERM drain test passes.
- Rollback rehearsed as a tag flip; migrations sequenced before traffic.
- Worker counts justified by measured memory, not folklore.
