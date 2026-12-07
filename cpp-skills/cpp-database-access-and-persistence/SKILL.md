---
name: cpp-database-access-and-persistence
description: Use when accessing databases and persistence layers from C++ applications. Covers connection pooling and lifecycle, prepared statements and parameter binding, transaction boundaries, result-set mapping, schema drift handling, ORM versus thin wrapper selection. Not for connection-string secret handling (out of scope for this area), protocol design (see cpp-serialization-and-protocol-handling), integration test harnesses (see cpp-integration-testing).
---

# Database Access And Persistence

## Scope
In: connection pool design and lifecycle, prepared statements and parameter binding, transaction boundaries and isolation choices, row-to-object mapping, schema versioning and drift handling, ORM versus thin-wrapper selection per workload.
Out (see other skills): credentials and connection-string secrets → out of scope for this area; wire and file encodings → cpp-serialization-and-protocol-handling; database-backed test harnesses → cpp-integration-testing; thread and coroutine mechanics behind async queries → cpp-concurrency-and-coroutines; RAII idiom details → cpp-raii-and-ownership; public API shape of a persistence library → cpp-api-and-library-design.

## Workflow
1. **Pick the access layer from the selection table** before writing any query. The deciding questions are query count, portability, and whether the object graph or the SQL is the source of truth.
2. **Design the pool around thread affinity**: most server drivers and SQLite connections are not shareable across threads, so hand out one connection per checkout, never per process. Size the pool from the server's connection limit, not from core count.
3. **Make every statement prepared and parameter-bound.** If a query string ever contains interpolated application data, treat it as a defect. Cache prepared statements per connection, keyed by SQL text.
4. **Draw transaction boundaries at the use case, not the function**: one user action equals one transaction. Keep transactions short — no network calls, UI waits, or file I/O inside one.
5. **Choose the isolation level per store** from the isolation table; state the choice in code (or a comment where the driver hides it) rather than trusting the default.
6. **Write an explicit row mapper** for each domain type: one function per type that reads columns by name into a value object. Never scatter `row[3]` indexing through business logic.
7. **Version the schema from the first migration**: a `schema_version` table plus forward-only, numbered migration files, applied at startup under an advisory lock. Refuse to open a database whose version is newer than the binary.
8. **Verify**: run the app twice against the same database (second run applies migrations idempotently), and grep the codebase for zero string-built SQL.

## Access layer selection
| Situation | Choice | Why |
|---|---|---|
| One embedded store (SQLite), few queries | thin wrapper over the C API | full query control, no dependency weight |
| Postgres/MySQL server app, SQL you want to own | libpqxx / MySQL Connector-C++ thin layer | prepared statements, server features, no magic |
| Many CRUD entities, schema mirrors classes | sqlpp11 or ODB-style ORM | compile-time-checked queries remove mapper boilerplate |
| Mixed: hot path is bespoke SQL, CRUD is bulk | thin wrapper for hot path + ORM for CRUD, one seam each | do not mix both in one module |

Prefer the thin wrapper when the team must reason about every query (performance, locking); prefer the ORM only when entity count makes hand-written mappers the dominant cost.

## Pooling and connection lifecycle
- Pool size = min(server `max_connections` − headroom, expected concurrent workers); a GUI app rarely needs more than 2–4, a server thread pool matches worker count.
- Checkout is RAII: a guard returns the connection on scope exit; a leaked connection is a bug, so the guard also validates liveness (`PQping`-equivalent or `SELECT 1`) on checkout from idle.
- Never store a connection in a long-lived object; store the pool reference and check out per operation.
- SQLite: open with WAL mode and `busy_timeout`; one writer at a time, so serialize writes through a single connection or a write queue.
- Reconnect policy: retry connection *establishment* with backoff; never auto-retry a failed transaction — its outcome is unknown until the isolation level and server state are checked.

## Statements, transactions, isolation
```cpp
// Prepared + bound: the only accepted query shape
auto st = conn.prepare("upsert_user",
    "INSERT INTO users(id, name) VALUES($1,$2) "
    "ON CONFLICT(id) DO UPDATE SET name = EXCLUDED.name");
st.bind(1, user.id).bind(2, user.name);
st.exec();
```
```cpp
// Transaction guard: commits at scope end, rolls back on any throw
Transaction tx(conn, Isolation::ReadCommitted);
adjust_balance(conn, from, -amt);
adjust_balance(conn, to, +amt);
tx.commit(); // forgotten commit == rollback, by design
```
| Store | Default isolation | Guidance |
|---|---|---|
| Postgres | Read committed | default is fine for most app work; use `SERIALIZABLE` + retry-on-40001 only for read-modify-write invariants |
| MySQL/InnoDB | Repeatable read | watch gap locks in wide updates; consider read-committed + explicit `FOR UPDATE` |
| SQLite | serializable | single writer; keep write transactions under milliseconds |

Never hold a transaction open across user interaction or a network round trip. Retry only idempotent statements or whole serializable transactions, with a bounded count.

## Row mapping and schema drift
- One mapper per type: `User row_to_user(const Row&)`, reading columns **by name**; positional access breaks silently on `ALTER TABLE`.
- Map to plain value objects; keep lazy-loaded relations out of the row type — fetch related rows in an explicit second query and decide there whether to batch (an `IN (...)` fetch) or accept N+1.
- Schema drift handling, in order: startup reads `schema_version`; if behind, apply numbered migrations forward-only inside a transaction; if ahead, refuse to start with an actionable message.
- On an unexpected "no such column" at runtime, fail loudly with the schema version in the error; never catch-and-continue with a degraded query.
- Migrations are append-only files, one per version, never edited after release; destructive changes (drop column) ship one release after the code stops reading the column.

## Rules
- Never build SQL by concatenation or formatting with application data; every value goes through a bound parameter.
- Never share one connection across threads concurrently; check out from the pool per operation.
- Never run a query without a transaction guard when it writes more than one row or reads-then-writes.
- Never leave transaction isolation implicit; it is named in code or in a comment at the pool's creation.
- Never read columns by position, and never let business code see raw result-set handles.
- Never auto-retry a failed transaction as if it were a read; unknown outcomes need an explicit recovery path.
- Prefer startup-time schema version checks over runtime column probing; drift must fail at open, not at first query.

## Done when
- Grep finds zero SQL strings assembled from variables; every statement is prepared with bound parameters.
- Every write path is wrapped in a transaction guard, and no transaction spans I/O outside the database (checked by code review of each guard's scope).
- The pool enforces one-connection-per-checkout with RAII return, and a stress test with more concurrent workers than pool size passes without sharing violations.
- Starting the binary against an older database applies pending migrations and is idempotent on a second run; against a newer database it exits with a version error.
- Each persisted domain type has exactly one named row mapper, and no positional column access exists in the codebase.
