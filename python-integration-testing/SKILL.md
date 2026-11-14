---
name: python-integration-testing
description: Use when testing interactions among components and external services. Covers test databases and containers, service fakes, end-to-end flows, isolated test environments. Not for isolated unit tests (see python-unit-testing), mocking internals (see python-test-fixtures-and-mocking).
---

# Python Integration Testing

## Scope
In: test databases and containerized dependencies, third-party service fakes, end-to-end journeys, isolated and disposable test environments.
Out (see other skills): isolated single-unit tests → python-unit-testing; in-process doubles and factories → python-test-fixtures-and-mocking; running suites in pipelines → python-ci-cd.

## Workflow
1. **Real dependencies wherever you can.** Your database, queue, and cache run for real in disposable containers; SQLite standing in for Postgres tests a different product. Fake only third-party services you cannot run locally.
2. **Provision ephemeral environments per run** with testcontainers (or a compose profile): fresh database per session, schema created by the real migrations (see python-orm-and-migrations), never hand-written test DDL.
3. **Isolate tests:** function-scoped transaction rollback (outer transaction + savepoints) by default; fresh database per module when tests run in parallel. No mutable state crosses test boundaries.
4. **Fake third-party services at the transport boundary** (respx/responses for HTTP, an in-process ASGI app for internal services). The fake asserts the *contract* — request shape, auth header, status handling — not call counts or internals.
5. **Layer end-to-end journeys:** one test per critical business journey through the full stack, happy path plus the one failure that matters. Edge cases belong one level down, never re-litigated at E2E depth.
6. **Keep a speed budget:** the integration suite stays under ~2–5 minutes. Anything slower is split, moved to nightly, or promoted to a unit test. All of it carries `@pytest.mark.integration` (boundary defined in python-unit-testing).
7. **Verify**: the suite passes on a clean machine with only Docker and uv installed, in random order, twice in a row.

## Real vs fake
| Dependency | Approach |
|---|---|
| Your Postgres/MySQL | real, containerized (testcontainers) |
| Your Redis/queue | real, containerized |
| Third-party SaaS API | transport-level fake asserting the contract |
| The clock | freezegun (see python-test-fixtures-and-mocking) |
| Filesystem (local files) | `tmp_path` fixture |

## Fixture pattern
```python
@pytest.fixture(scope="session")
def pg_container():
    with PostgresContainer("postgres:16") as pg:      # testcontainers
        yield pg

@pytest.fixture
def db(pg_container):
    conn = create_engine(pg_container.get_connection_url())
    txn = conn.begin()
    yield Session(bind=conn)
    txn.rollback()          # per-test isolation via savepoint pattern
```

## Contract fake example
```python
def test_charge_sends_contract(respx_mock):     # respx against httpx
    route = respx_mock.post("https://api.pay.example/v1/charges").mock(
        return_value=httpx.Response(200, json={"id": "ch_1"})
    )
    charge_order(order)
    assert route.called
    body = json.loads(route.calls.last.request.content)
    assert body["amount"] == 1999 and "idempotency-key" in route.calls.last.request.headers
```

## Rules
- Never point tests at shared, staging, or production infrastructure or real third-party accounts.
- Never substitute SQLite for a production RDBMS.
- No `time.sleep` for readiness — poll with a timeout helper.
- Fakes assert contracts (request shape, auth, status handling), never call counts or private state.
- Every integration test cleans up via rollback or an ephemeral container; nothing persists between runs.

## Done when
- A fresh clone with Docker + uv runs the suite green, in random order, twice consecutively.
- Database tests run against the real production engine via containers; schema comes from migrations.
- All third-party traffic goes through contract-asserting fakes; no real credentials exist in test config.
- Suite runtime is within budget and every test carries the `integration` marker.
