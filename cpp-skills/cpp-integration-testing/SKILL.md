---
name: cpp-integration-testing
description: Use when verifying C++ component interactions, external services, and end-to-end behavior. Covers test harness layout, process-level fakes, database and network stubs, failure injection, end-to-end scenarios, test data management, isolation between suites. Not for isolated unit tests (see cpp-unit-testing), mocking internals (see cpp-mocking-and-test-doubles), property and fuzz invariant testing (see cpp-fuzz-and-property-testing).
---

# C++ Integration and System Testing

## Scope
In: the integration tier's harness layout, process-level fakes and stub servers on ephemeral ports, database and broker stubs, failure injection at external boundaries, end-to-end scenarios, test data management, isolation between suites, and label/suite wiring so the tier runs on its own.
Out (see other skills): isolated unit tests → cpp-unit-testing; in-process doubles → cpp-mocking-and-test-doubles; malformed-input and invariant search → cpp-fuzz-and-property-testing; coverage measurement → cpp-code-coverage; pipeline stages → cpp-ci-cd; schema and pooling design → cpp-database-access-and-persistence; service deployment and diagnostics → cpp-linux-services-and-diagnostics.

## Workflow
1. **Draw the boundary per test**: name the components actually exercised. A test exercising one component is a unit test → cpp-unit-testing; a test only checking wire-format round-trips belongs to cpp-serialization-and-protocol-handling.
2. **Lay out the tier separately** from unit tests (`tests/integration/`), with one harness target owning every process, socket, and temp directory the suite starts; the tier runs via `ctest -L integration` or `meson test --suite integration`.
3. **Prefer process-level fakes over real services**: a stub server inside the harness or a small helper binary, bound to port 0 and handed to the system under test through its normal configuration path (argv, env, config file) — never a test-only hook, never a hardcoded port.
4. **Stub stateful backends** (database, broker): a real engine in a per-test temp directory or container, seeded from a fixture script; give each test a unique database name or key prefix so parallel workers never collide.
5. **Inject failures at the fake's transport seam**, never with test-only branches in production code: refused connects, delays past the timeout, mid-response disconnects, error statuses, corrupt payloads. Every external boundary gets at least one injected-failure scenario.
6. **Write end-to-end scenarios as one golden path per user-visible flow** plus one failure scenario per boundary; keep the count small — the tier proves wiring, not the input space → cpp-fuzz-and-property-testing.
7. **Manage test data as local fixtures**: seed files beside the test that uses them, identifiers generated from pid plus counter, no shared mutable dataset across tests.
8. **Enforce isolation**: every child process is started by the harness and killed and reaped in an RAII destructor; every temp root is `mkdtemp`-created and removed; the tier must pass shuffled and in parallel.
9. **Verify**: run the tier twice at `-j $(nproc)` with shuffled order, `ps` shows no orphan processes afterwards, and breaking one boundary makes exactly the tests covering it fail.

## Tier layout
```
tests/
├── unit/            fast, no I/O, no processes → cpp-unit-testing
└── integration/
    ├── harness/     stub servers, process guards, seeders
    ├── storage/     database and broker stub tests
    ├── transport/   network stubs, failure injection
    └── e2e/         golden-path scenarios
```

## Process-level fake on an ephemeral port
```cpp
class StubServer {                     // harness-owned, RAII lifetime
public:
  StubServer() { bind(port_0); }       // OS assigns the port; read it back
  ~StubServer() { stop(); join(); }    // never leak a process or a socket
  uint16_t port() const;
  void enqueue(Reply);                 // canned responses, FIFO
  void fail_next(Fault);               // Delay | Http500 | HalfClose | CorruptBody
  std::vector<Request> requests() const;
};
```
For an out-of-process stub, spawn a helper binary with `posix_spawn` → cpp-processes-signals-and-ipc, read its assigned port from stdout, and kill it in the destructor.

## Failure injection
| Fault | Inject at | Verifies |
|---|---|---|
| connect refused | stub not listening on the advertised port | retry and backoff policy |
| response slower than timeout | stub sleeps before replying | timeout handling, no thread or fd leak |
| mid-response disconnect | stub closes the socket after half the body | partial-read handling, idempotent retry |
| error status or malformed frame | stub returns 500 or a corrupt frame | error contract → cpp-error-handling |
| slow consumer | stub reads one byte at a time | buffer bounds, no unbounded queue |
| expired lease or stale lock | stub TTL shorter than the test's work | lease renewal, stale-owner recovery |

## Wiring the tier
```cmake
add_executable(integration_storage tests/integration/storage_test.cpp)
target_link_libraries(integration_storage PRIVATE app_lib harness)
gtest_discover_tests(integration_storage
  DISCOVERY_MODE PRE_TEST PROPERTIES LABELS "integration" TIMEOUT 120)
```
```meson
test('storage', integration_storage,
  suite: 'integration', timeout: 120)
```
Every integration test carries a timeout: a hung stub must fail one test, not the pipeline → cpp-ci-cd.

## Rules
- Never bind a fixed port or a remembered port range; bind port 0 and pass the assignment through configuration.
- Never reach the public internet, a real third-party service, or a shared development database from the tier.
- Never start a process outside the harness; every child is killed and reaped in an RAII destructor.
- Never share mutable state (database, directory, key prefix) between tests that can run in parallel.
- Never add test-only branches or hooks to production code; inject faults through the fake's public knobs.
- Never fold the integration tier into the default run of a library's consumers; gate it by label so `ctest` without `-L integration` starts no stubs.
- Prefer one seed file per test over a global fixture dataset.

## Done when
- `ctest -L integration` (or `meson test --suite integration`) runs the tier alone, and the unit tier runs with no stub process ever starting.
- Two consecutive tier runs at `-j $(nproc)` with shuffled order pass identically; `ps` lists no leftover harness processes and the temp root is empty.
- Every external boundary in the system has at least one passing injected-failure scenario.
- Grepping the tier for hardcoded ports, hostnames, or absolute paths finds none; endpoints appear only via harness-passed configuration.
- Every integration test has a timeout recorded in the build files.
