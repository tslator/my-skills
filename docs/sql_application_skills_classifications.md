# Skills Classifications for SQL-Backed Application Development

A technology-neutral catalog for codifying engineering practices, coding standards, review criteria, and reusable development skills. Apply database-specific guidance where SQL dialects, transactional semantics, or operational capabilities differ.

| Classification | Skill | Description |
|---|---|---|
| Architecture and boundaries | Data ownership | Define the authoritative owner of each dataset and which application components may read or modify it; avoid uncontrolled cross-service writes. |
| Architecture and boundaries | Persistence boundaries | Keep SQL and persistence concerns behind explicit application boundaries without obscuring transaction scope or query cost. |
| Architecture and boundaries | Invariant placement | Enforce invariants in database constraints when expressible, and coordinate remaining business rules in application logic within appropriate transactions. |
| Architecture and boundaries | Workload characterization | Document access patterns, data volume, growth, latency targets, consistency requirements, and retention before choosing schemas and access strategies. |
| Architecture and boundaries | Database capability selection | Choose database features against documented requirements; explicitly record portability tradeoffs rather than targeting an unspecified lowest common denominator. |
| Schema and data modeling | Entity and relationship modeling | Identify entities, cardinality, optionality, and ownership; model relationships explicitly rather than encoding them in loosely structured strings. |
| Schema and data modeling | Key design | Select stable primary keys and appropriate candidate keys; evaluate key width, generation strategy, locality, and exposure outside the application. |
| Schema and data modeling | Referential integrity | Use foreign keys where supported and operationally appropriate; define deletion and update behavior deliberately and test it. |
| Schema and data modeling | Constraint design | Express required values, uniqueness, and valid ranges with NOT NULL, UNIQUE, and CHECK constraints as supported by the chosen database. |
| Schema and data modeling | Normalization and denormalization | Start from a model that avoids update anomalies; denormalize only for measured needs and define how derived copies remain consistent. |
| Schema and data modeling | Data type selection | Choose types that reflect domain meaning, precision, range, and expected operations; avoid storing all values as text. |
| Schema and data modeling | Null semantics | Define what NULL means for each nullable field and account for SQL three-valued logic in comparisons, aggregates, and uniqueness behavior. |
| Schema and data modeling | Numeric and monetary precision | Use suitable exact numeric or integer representations for exact quantities; specify scale, rounding, currency, and overflow handling. |
| Schema and data modeling | Temporal modeling | Distinguish instants, local dates, local times, durations, and time zones; define precision and conversion rules and test daylight-saving boundaries where relevant. |
| Schema and data modeling | Text and collation semantics | Define encoding, case sensitivity, collation, normalization, and length expectations; align comparison and uniqueness rules with domain requirements. |
| Schema and data modeling | Tenant data modeling | Choose an isolation model and ensure tenant identity participates in relevant keys, relationships, constraints, and access paths. |
| SQL style and conventions | Identifier conventions | Establish consistent naming, casing, pluralization, and abbreviation rules for schema objects; avoid ambiguous or unnecessarily quoted identifiers. |
| SQL style and conventions | Query formatting | Standardize indentation, keyword casing, clause layout, and line breaks; automate formatting with tools that understand the selected dialect. |
| SQL style and conventions | Explicit column selection | List required columns instead of using SELECT * in application queries; make projections and result contracts intentional. |
| SQL style and conventions | Explicit joins and qualification | Use explicit JOIN syntax, clear aliases, and qualified column references where ambiguity is possible; review join cardinality. |
| SQL style and conventions | Parameter conventions | Standardize parameter naming or placeholder usage and binding types according to the actual driver; never interpolate untrusted values into SQL. |
| SQL style and conventions | Readable query composition | Structure complex queries with descriptive aliases, CTEs, or subqueries when they improve clarity; verify execution behavior rather than assuming a performance benefit. |
| SQL style and conventions | Deterministic results | Specify ORDER BY whenever ordering matters and include a unique tie-breaker for stable pagination, ranking, and reproducible outputs. |
| SQL style and conventions | Query documentation | Explain business intent, non-obvious semantics, and measured workarounds; avoid comments that merely restate the SQL. |
| Application data access | Safe query construction | Bind data values and allowlist dynamic identifiers or sort expressions that cannot be bound; preserve these safeguards when using query builders or ORMs. |
| Application data access | ORM and query-builder discipline | Understand generated SQL, relationship-loading behavior, transaction boundaries, and change tracking; use explicit SQL when it produces clearer or more appropriate behavior. |
| Application data access | Result mapping and contracts | Map result types and nullability explicitly; distinguish missing records, empty results, mapping failures, and database errors. |
| Application data access | Connection lifecycle | Acquire connections for bounded units of work and always release them; account for connection-pool limits, transaction pinning, and leaked sessions. |
| Application data access | Timeouts and cancellation | Set explicit connection, statement, and transaction deadlines as supported; propagate cancellation and understand whether work may continue after a client timeout. |
| Application data access | Pagination and streaming | Choose offset, keyset, or streaming access based on ordering and workload; bound memory usage and document behavior under concurrent changes. |
| Application data access | Efficient relationship loading | Detect and prevent N+1 queries with appropriate joins, prefetching, or batched reads; avoid replacing them with unbounded result expansion. |
| Application data access | Bounded bulk operations | Batch large writes and reads using appropriate database mechanisms; respect parameter limits, lock duration, transaction size, and memory budgets. |
| Application data access | Error translation | Translate database failures into stable application-level outcomes while preserving diagnostic context and avoiding disclosure of sensitive internals. |
| Transactions and concurrency | Transaction scoping | Make transaction ownership explicit and keep atomic units short; avoid holding database transactions open during user interaction or slow external calls. |
| Transactions and concurrency | Isolation-level selection | Choose isolation based on required guarantees and database-specific semantics; test relevant anomalies instead of relying on isolation-level names alone. |
| Transactions and concurrency | Concurrency-safe updates | Prevent lost updates with atomic expressions, version checks, locking, or other appropriate mechanisms; verify affected-row counts. |
| Transactions and concurrency | Locking and deadlock control | Understand lock scope and acquisition order; use consistent ordering where practical and handle deadlock failures with bounded retries when safe. |
| Transactions and concurrency | Race-safe creation and upserts | Rely on suitable uniqueness constraints and database-supported conflict handling rather than assuming check-then-insert logic is race-free. |
| Transactions and concurrency | Retry safety | Retry only classified transient failures with bounded attempts and backoff; replay the correct transaction scope and protect against duplicated effects. |
| Transactions and concurrency | Idempotent writes | Design durable idempotency keys or equivalent safeguards for repeatable requests, including concurrent duplicates and ambiguous commit outcomes. |
| Transactions and concurrency | Database and message coordination | Use patterns such as a transactional outbox when database changes and message publication must be coordinated; design consumers for duplicate delivery. |
| Security and privacy | Least-privilege access | Separate application, migration, administrative, and read-only privileges; grant only the operations and objects each role needs. |
| Security and privacy | Secret management | Obtain credentials through approved secret-management mechanisms; rotate them and keep them out of source code, connection-string logs, and test fixtures. |
| Security and privacy | Secure connections and storage | Configure transport encryption and certificate verification; apply storage encryption and key-management controls according to the threat model. |
| Security and privacy | Authorization at the data boundary | Enforce record- and operation-level authorization consistently; use database policies where appropriate and test all application access paths. |
| Security and privacy | Tenant isolation enforcement | Scope tenant access centrally where practical and add defense-in-depth controls; test that joins, background jobs, exports, and administrative paths cannot leak tenant data. |
| Security and privacy | Sensitive-data minimization | Collect and retain only necessary sensitive data; redact logs and traces and define masking, deletion, and access requirements. |
| Security and privacy | Auditing | Record required actor, action, target, and timing information with appropriate integrity and access controls; avoid copying unnecessary secrets or personal data into audit records. |
| Performance and scalability | Execution-plan analysis | Read estimated and actual plans where available; inspect cardinality estimates, access paths, joins, sorting, spills, and observed execution costs. |
| Performance and scalability | Index design | Design indexes for measured filtering, joins, ordering, and uniqueness needs; evaluate column order, selectivity, coverage, and write overhead. |
| Performance and scalability | Index-friendly predicates | Avoid unnecessary expressions, implicit conversions, and incompatible comparisons that prevent useful index access; verify behavior with plans. |
| Performance and scalability | Query and round-trip budgets | Set workload-specific query-count, latency, and result-size budgets; measure representative requests rather than optimizing isolated queries only. |
| Performance and scalability | Statistics and maintenance awareness | Understand how statistics and maintenance affect query plans and storage; coordinate application workloads with database-specific maintenance needs. |
| Performance and scalability | Caching correctness | Define cache ownership, keys, expiration, invalidation, and acceptable staleness; protect against stampedes and authorization leaks. |
| Performance and scalability | Read scaling and replica lag | Route reads deliberately and account for lag, read-after-write expectations, failover behavior, and transaction requirements. |
| Performance and scalability | Partitioning and archival | Use partitioning or archival for demonstrated access or lifecycle needs; validate pruning, key restrictions, maintenance, and cross-partition operations. |
| Migrations and schema evolution | Versioned migrations | Store ordered schema and data migrations in version control; track applied changes and avoid modifying migrations already deployed to shared environments. |
| Migrations and schema evolution | Backward-compatible deployment | Use expand-and-contract changes so old and new application versions can coexist during rollout; remove obsolete structures only after compatibility is verified. |
| Migrations and schema evolution | Safe data backfills | Make backfills restartable, observable, bounded, and concurrency-aware; throttle work and validate completion before enforcing new assumptions. |
| Migrations and schema evolution | DDL risk assessment | Check database- and version-specific locking, rewrite, transaction, and online-operation behavior before applying schema changes to production. |
| Migrations and schema evolution | Recovery-oriented migration design | Define whether rollback, roll-forward, or restore is the safe recovery path; rehearse destructive changes and state how lost data would be recovered. |
| Migrations and schema evolution | Schema drift detection | Detect differences between expected and deployed schemas; prevent undocumented manual changes from silently becoming application dependencies. |
| Testing and verification | Real-engine integration tests | Test SQL behavior against the intended database engine and relevant version; do not treat mocks or a different engine as proof of compatibility. |
| Testing and verification | Constraint and boundary tests | Test invalid values, duplicate keys, missing references, NULL behavior, precision limits, collation behavior, and temporal boundaries as applicable. |
| Testing and verification | Concurrency tests | Exercise competing transactions, duplicate requests, deadlocks, isolation assumptions, and lost-update scenarios with controlled interleavings where practical. |
| Testing and verification | Migration verification | Test clean installation, upgrades from supported schema states, mixed-version compatibility, backfills, and the chosen recovery path. |
| Testing and verification | Representative test data | Use deterministic fixtures and realistic data distributions and cardinalities; sanitize production-derived data and isolate test tenants and environments. |
| Testing and verification | Performance regression testing | Track representative query and request performance under realistic data sizes and concurrency; investigate plan changes and resource regressions. |
| Testing and verification | Failure-path testing | Test timeouts, connection loss, exhausted pools, unavailable replicas, partial failures, and uncertain commit outcomes; verify cleanup and retry behavior. |
| Operations and reliability | Database observability | Monitor query latency, error rates, transaction duration, locks, pool saturation, and relevant database resource metrics; redact captured query data. |
| Operations and reliability | Backup and restore validation | Define recovery-point and recovery-time objectives; verify backups through actual restore exercises and validate application usability after recovery. |
| Operations and reliability | Capacity and connection planning | Budget connections and resources across application instances, workers, migrations, and administrative tasks; account for autoscaling and failover. |
| Operations and reliability | Incident diagnosis and runbooks | Document safe procedures for slow queries, blocking, deadlocks, connection exhaustion, failed migrations, and replication issues, including escalation and recovery checks. |
| Operations and reliability | Retention and deletion operations | Implement auditable retention and deletion workflows across primary data, replicas, caches, exports, and backups according to applicable requirements and recovery policies. |
| Governance and maintainability | Architecture decision records | Record important database decisions, alternatives, assumptions, and operational consequences; revisit them when workload or requirements change. |
| Governance and maintainability | Automated standards enforcement | Encode applicable conventions in formatters, linters, migration checks, static analysis, and CI gates; document justified exceptions. |
| Governance and maintainability | Database-focused code review | Review correctness, authorization, transaction scope, query cost, migration safety, observability, and recovery implications as part of ordinary application review. |
| Governance and maintainability | Data dictionary and ownership | Maintain definitions, owners, sensitivity, lifecycle rules, and key constraints for important data elements so application teams share consistent semantics. |
| Governance and maintainability | Database and driver lifecycle | Track supported database, driver, and ORM versions; test upgrades for changed SQL behavior, type mappings, query plans, and operational compatibility. |
