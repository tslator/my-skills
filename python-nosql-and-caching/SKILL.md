---
name: python-nosql-and-caching
description: Use when working with document, key-value, and cache stores. Covers Redis and document-store client patterns, cache invalidation, TTLs, store-appropriate serialization. Not for in-process caching (see python-performance-optimization), relational stores (see python-relational-database-access).
---

# Python NoSQL and Caching

## Scope
In: Redis key-value/cache patterns, document-store client usage, cache key and TTL design, invalidation strategy, store-appropriate serialization.
Out (see other skills): in-process `functools.cache` → python-performance-optimization; relational stores and their pooling → python-relational-database-access; codec internals → python-data-serialization; durable queues/streams → python-messaging-and-events.

## Workflow
1. **Fit the store to the access pattern.** Redis: cache, sessions, counters, rate limits, short-lived coordination. Document store: schema-light nested records read by known keys. Anything needing cross-entity joins or multi-document transactions is relational — hand off (see python-relational-database-access).
2. **Configure clients defensively.** `redis.Redis.from_url(url)` with URL from settings (see python-configuration-management); always set `max_connections`, `socket_timeout`, and `socket_connect_timeout` — a default client lets one hung Redis hang the whole app. Mongo: set `serverSelectionTimeoutMS`.
3. **Design cache keys as namespaced, versioned statements of dependencies**: `myapp:v1:user:{id}:summary`. The version prefix replaces invalidation sweeps — bump `v1→v2` when the value's shape or inputs change.
4. **Every key gets a TTL, jittered ±15%.** No unbounded keys. Protect cold-miss stampedes: single-flight the refill with a `SET NX` lock (or serve stale while refactoring) so one hot key cannot take out the source.
5. **Prefer TTL + versioned namespaces over delete-on-write invalidation.** When write-through delete is required, delete *after* the source commit and document the staleness window.
6. **Serialize with a version field**: JSON with `{"v": 1, ...}` (or msgpack) validated at read. Never pickle untrusted bytes — it is an RCE vector. Keep values under a stated size budget (~100 KB); above it, compress or store a pointer.
7. **Document stores: model to the query, not the entity.** Embed small read-together sub-documents; reference large or independently-queried ones. Create an index for every production query; validate writes with a pydantic model — schema-free means schema-by-discipline, not no-schema.
8. **Verify**: integration tests run against real Redis/Mongo in containers (see python-integration-testing); a cache-store outage degrades to the source instead of failing requests.

## Stampede-safe read-through
```python
def get_user_summary(r: redis.Redis, user_id: int) -> dict:
    key = f"myapp:v1:user:{user_id}:summary"
    if raw := r.get(key):
        return json.loads(raw)
    lock = r.set(key + ":lock", "1", nx=True, ex=10)
    value = load_from_source(user_id)          # only one request refills
    ttl = random.randint(2550, 3450)           # 3000s ± 15% jitter
    r.set(key, json.dumps({"v": 1, **value}), ex=ttl)
    if lock:
        r.delete(key + ":lock")
    return value
```

## Store fit
| Need | Store |
|---|---|
| Cache / session / counter / rate limit | Redis |
| Nested record read by id, evolving shape | document store |
| Joins, multi-row invariants, reporting | relational → python-relational-database-access |
| Durable work queue / event log | → python-messaging-and-events |

Document-store access pattern:
```python
db.orders.create_index([("customer_id", 1), ("created_at", -1)])   # ships with the code
doc = db.orders.find_one({"_id": oid}) or OrderIn.model_validate(...)  # validate at write
db.orders.insert_one(OrderIn.model_validate(payload).model_dump())
```

## Rules
- Every Redis key is namespaced, versioned, and has a TTL with jitter — no exceptions.
- No `pickle` (or `marshal`) for stored values; JSON/msgpack with a version field only.
- Every client sets connect/read timeouts and a bounded pool.
- Cache failures degrade to the source; a Redis outage must never crash a request path.
- No production document-store query without a backing index (checked in review).

## Done when
- All new keys carry namespace+version, TTL, and jitter; hot-miss refills are single-flighted.
- Clients configure timeouts and pool bounds; store outage behavior is tested to degrade gracefully.
- Stored payloads are versioned JSON/msgpack under the size budget.
- Every new document-store query has a declared index; container-backed integration tests pass.
