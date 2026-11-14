---
name: python-relational-database-access
description: Use when querying and updating relational databases directly. Covers DB-API and async drivers, parameterized queries, transactions and isolation levels, connection pooling, query-plan tuning. Not for ORM usage and schema migrations (see python-orm-and-migrations), document/key-value stores (see python-nosql-and-caching).
---

# Python Relational Database Access

## Scope
In: direct SQL via DB-API/async drivers, parameterization, transaction and isolation design, connection pooling, query-plan tuning.
Out (see other skills): ORM sessions and Alembic migrations → python-orm-and-migrations; document/key-value stores → python-nosql-and-caching; disposable test databases → python-integration-testing.

## Workflow
1. **Pick one driver and one access layer.** Postgres: `psycopg` (v3), sync or async; `asyncpg` when the app is asyncio-first and Postgres-only. All SQL lives in a repository module — drivers never leak into business code.
2. **Parameterize everything.** Placeholders always, even for "just an id". Identifiers that must be dynamic (table/column names) come from a whitelist and are quoted with the driver's identifier helper — never interpolated.
3. **Draw explicit transaction boundaries** per unit of work (`with conn.transaction():`). Keep transactions short: no HTTP calls, no file I/O, no user interaction inside one.
4. **Choose isolation deliberately.** Default read-committed is fine for single-statement writes. For read-modify-write invariants (inventory, balances), use `SELECT … FOR UPDATE` or `SERIALIZABLE` and note in code which invariant the level guards.
5. **Map driver errors to domain errors** (see python-error-handling): unique violation → `ConflictError`, serialization/deadlock failure → transient. Retry transient failures only at the transaction boundary, with bounded backoff.
6. **Configure pooling from the database's limits**, not guesses: long-running servers use a bounded queue pool sized so `instances × pool_size < max_connections`; serverless or PgBouncer transaction-mode setups use `NullPool`. Connections are checked out briefly via context managers (see python-resource-management).
7. **Tune with plans, not hopes:** run `EXPLAIN (ANALYZE, BUFFERS)` before adding any index; composite index column order = equality columns first, then range; eliminate N+1 by batching (`IN`, `JOIN`). Re-run the plan after the change to prove it improved.
8. **Verify**: integration tests run against the real engine (see python-integration-testing), and grep shows no string-built SQL.

## Parameterization
```python
cur.execute("SELECT * FROM orders WHERE sku = %s AND qty > %s", (sku, qty))     # right
cur.execute(f"SELECT * FROM orders WHERE sku = '{sku}'")                          # never
cur.execute(sql.SQL("SELECT {} FROM orders").format(sql.Identifier(col)))         # dynamic idents: whitelist + Identifier
```

## Isolation decisions
| Pattern | Mechanism |
|---|---|
| Single-statement write | default read-committed |
| Read-modify-write of one row | `SELECT … FOR UPDATE` |
| Multi-row invariant (sums, uniqueness over sets) | `SERIALIZABLE` + retry on 40001 |
| Reporting snapshot | read-only transaction / replica |

## Pool sizing
```python
# long-running server: bounded pool
# 4 instances x (pool_size 8 + max_overflow 4) = 48 < max_connections 100
engine_or_pool(pool_size=8, max_overflow=4, pool_timeout=5)

# serverless / PgBouncer transaction mode: no client-side pool
engine_or_pool(pool_class=NullPool)
```
Transient-failure retry wraps the whole unit of work:
```python
@retry(retry=retry_if_exception_type(TransientDBError), stop=stop_after_attempt(3),
       wait=wait_exponential_jitter(initial=0.05))
def transfer(...): ...        # re-runs the full transaction, not a statement
```

## Rules
- Never build SQL by string formatting, concatenation, or f-strings — placeholders or `sql.Identifier` from a whitelist only.
- No network calls or disk I/O inside transactions.
- Deadlock/serialization retries happen only at the transaction boundary and are bounded.
- Pool size is derived from `max_connections` and instance count; the derivation is in the config comment.
- Every production query pattern has had `EXPLAIN (ANALYZE, BUFFERS)` run on it at least once.

## Done when
- Grep finds no f-string/`%`/concat-built SQL in the diff; all parameters are bound.
- Transaction boundaries are explicit and free of I/O; isolation choices are annotated with the invariant they protect.
- Pool config documented with its sizing derivation.
- Tuning changes carry before/after `EXPLAIN` output; transient-error retries are bounded and tested.
