---
name: python-logging-and-observability
description: Use when adding useful logs, metrics, and diagnostics to applications. Covers logging configuration, structured logging, correlation IDs, metrics and tracing hooks, log hygiene. Not for interactive debugging (see python-debugging), runtime environments (see python-deployment).
---

# Python Logging and Observability

## Scope
In: logging configuration, structured log events, correlation ids, metrics design, tracing hooks, log hygiene.
Out (see other skills): interactive investigation → python-debugging; runtime log collection → python-deployment; exception taxonomy → python-error-handling; sensitivity classification → python-application-security.

## Workflow
1. **Configure once.** A single `dictConfig` at app bootstrap (environment-selected via settings — see python-configuration-management). Libraries only `logging.getLogger(__name__)` and propagate — never `basicConfig`, never attach handlers. Root handler writes JSON to stdout; collection is the platform's job (see python-deployment).
2. **Logs are structured events:** timestamp, level, logger, a stable dot-namespaced `event` (`order.cancelled`), and typed key-values. Use a formatter that whitelists `extra` keys (the `extra={"message":…}` collision is the classic silent bug). JSON in prod, human-readable in dev, switched by config.
3. **One correlation id per story.** Middleware generates/accepts `X-Request-ID`, stores it in a `contextvars` ContextVar, and the formatter stamps every record; propagate it on outbound calls and job payloads (see python-api-integration, python-background-jobs) so one id reconstructs a request's whole path.
4. **Levels are action contracts:** ERROR = a human must act (alert-worthy); WARNING = self-recovered anomaly (watch); INFO = business milestones; DEBUG = developer breadcrumbs, off in prod. If nobody acts on ERRORs, they are WARNINGs.
5. **Metrics carry the aggregates, logs the narrative.** Counters/histograms for every SLO'd path (rate, errors, p99 duration, queue depth, retries); never count with log lines. Prometheus naming (`http_request_duration_seconds` histogram); **labels are bounded enums only** — user ids and free strings are cardinality bombs.
6. **Tracing hooks:** OpenTelemetry instrumentation at framework boundaries (HTTP server/client, DB); spans wrap units of work, not every function; trace id rides the same ContextVar as the request id.
7. **Hygiene:** no PII or secrets in log output (denylist + review — see python-application-security); truncate long messages; no logging inside tight loops (sample or aggregate); silence chatty third-party loggers (`uvicorn.access` off for health checks); retention window stated.
8. **Verify**: a smoke test proves one request emits correlated JSON lines end-to-end; an ERROR-rate alert is wired and fired once in staging; log volume fits its budget.

## dictConfig skeleton
```python
LOGGING = {"version": 1,
  "formatters": {"json": {"()": JsonFormatter, "keys": ["event", "order_id", "corr_id"]}},
  "handlers": {"stdout": {"class": "logging.StreamHandler", "formatter": "json"}},
  "root": {"handlers": ["stdout"], "level": os.getenv("LOG_LEVEL", "INFO")},
  "loggers": {"uvicorn.access": {"handlers": [], "propagate": False}}}
```

## Correlation context
```python
CORR_ID: ContextVar[str] = ContextVar("corr_id", default="-")
# middleware: token = CORR_ID.set(request_id or uuid4())   → stamped on every record
```

## Metrics hooks
```python
REQUEST_LATENCY = Histogram("http_request_duration_seconds", "latency",
                            labels=["method", "route", "status"])   # bounded labels only
QUEUE_DEPTH = Gauge("jobs_queue_depth", "pending jobs", labels=["queue"])
```

## Level contract
| Level | Meaning | Audience |
|---|---|---|
| ERROR | failed, human must act | pager |
| WARNING | degraded, self-recovered | dashboard |
| INFO | business milestone (order placed) | audit trail |
| DEBUG | breadcrumbs | developers only, prod-off |

## Rules
- Libraries never configure logging; one dictConfig owns everything.
- Prod logs are JSON with stable event names and the correlation id.
- No PII/secrets in logs; message lengths bounded; no tight-loop logging.
- Metrics for counting, logs for stories; labels are bounded enums only.
- ERROR means alert-worthy — reclassify anything nobody acts on.

## Done when
- dictConfig is the single config point; JSON + correlation proven by an end-to-end test.
- SLO'd paths expose rate/error/duration metrics with bounded labels.
- ERROR-rate alert wired and demonstrated; noisy third-party loggers silenced.
- A PII/secret review signed off the log statement inventory.
