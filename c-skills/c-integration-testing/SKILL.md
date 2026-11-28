---
name: c-integration-testing
description: Use when testing interactions between modules and external systems. Covers test harness layout, temporary files and sockets, network fixtures and loopback services, subprocess drivers, deterministic seeding, isolated environments in CI. Not for isolated unit tests (see c-unit-testing), test doubles (see c-mocking-and-test-doubles), hardware rigs (see c-embedded-testing).
---

# Integration Testing

## Scope
In: tests that drive two or more real components together — this project's modules plus a real file system, socket, pipe, subprocess or database — with no test doubles.
Out (see other skills): one function in isolation → c-unit-testing, seams and fakes → c-mocking-and-test-doubles, coverage policy → c-code-coverage, hardware rigs → c-embedded-testing, pipeline plumbing and service containers → c-ci-cd.

## Where the boundary is
| What the test drives | Kind | Owner |
|---|---|---|
| One function, all inputs passed in | unit | c-unit-testing |
| Two of our modules over a real pipe or socket | integration | this skill |
| Our code plus a real file, socket, subprocess or database | integration | this skill |

Decision rule: if every external dependency is replaced by a double, it is a unit test — move it. If two or more real components meet over a real OS interface, it belongs here, and it must earn its place by exercising that interface rather than a business rule a unit test covers in milliseconds.

## Workflow
1. **Classify** each test with the table above before writing it; anything that only needs a stub belongs in the unit suite.
2. **Build a separate suite**: `tests/integration/` beside the unit tests, with its own CTest label or Meson suite, so the fast suite stays fast.
3. **Give every test its own world**: a fresh `mkdtemp` directory, a kernel-assigned free port, a unique database or file prefix.
4. **Preflight dependencies and skip when absent**: probe the service, then exit 77 with a printed reason — a skipped test with a reason beats a red pipeline on a laptop.
5. **Drive the binary under test as a subprocess** (or an in-process loopback peer): assert on exit status, produced files and the documented exit-code contract, and print the temp dir, seed and captured stream paths so a failure is self-describing.
6. **Verify**: run the suite twice back-to-back and in reverse order; identical results prove no order dependence and no leftover state.

## Harness layout and build wiring
```text
tests/test_widget.c                                # unit suite  -> ctest -LE integration
tests/integration/test_*.c  fixtures/  helpers/itest.h   # this suite -> ctest -L integration
```
```cmake
file(GLOB IT_SOURCES tests/integration/test_*.c)
foreach(src ${IT_SOURCES})
  get_filename_component(n ${src} NAME_WE)
  add_executable(${n} ${src}); target_link_libraries(${n} PRIVATE project_core itest_helpers)
  add_test(NAME it_${n} COMMAND ${n})
  set_tests_properties(it_${n} PROPERTIES LABELS "integration" TIMEOUT 30 SKIP_RETURN_CODE 77 ENVIRONMENT "TZ=UTC;LC_ALL=C")
endforeach()
```
Run this suite alone with `ctest -L integration --output-on-failure`, the unit suite alone with `ctest -LE integration`; Meson: `test('client_server', exe, suite: 'integration', timeout: 30)`. Keep the timeout near 30 s — a test needing much longer waits wrongly or is really two tests.

## Per-test isolation
```c
char tmpl[] = "/tmp/proj-it-XXXXXX";          /* or $TMPDIR, never the source tree */
const char *dir = mkdtemp(tmpl);
int fd = socket(AF_INET, SOCK_STREAM, 0);     /* free port: bind 0, read it back */
struct sockaddr_in a = { .sin_family = AF_INET, .sin_port = 0, .sin_addr.s_addr = htonl(INADDR_LOOPBACK) };
bind(fd, (struct sockaddr *)&a, sizeof a);
socklen_t len = sizeof a; getsockname(fd, (struct sockaddr *)&a, &len); /* a.sin_port: a port nobody else has */
```
- Never hard-code `8080`, `5432` or a fixed socket path: two CI jobs on one runner then fight each other and the failure looks like a product bug.
- Derive every name from the temp dir or the port (`snprintf(path, n, "%s/out.log", dir)`, `db = itest_<pid>_<seq>`) and drop it in teardown, which must also run on assertion failure (checked fixtures, `CR_FINI`) and tolerate a half-created world: remove the dir, close fds, kill the child, unlink the socket.

## Fixtures for external services
| Dependency | Fixture | Service missing |
|---|---|---|
| TCP peer | loopback server thread in-process, or a second test binary | skip (77) if `bind` fails |
| Local RPC | `AF_UNIX` socket pair, real `sendmsg`/`recvmsg` | run it — nothing external needed |
| Serial or line peer | `socat -u PTY,raw,echo=0 EXEC:'./fake_peer'` | skip if `socat` is not installed |
| Database | `initdb` into the temp dir, or a container CI already started | preflight `SELECT 1`, skip on failure |

```c
static void require_tcp(const char *host, int port)   /* call from every fixture */
{   int fd = connect_timeout(host, port, 250);        /* 250 ms probe, never hangs */
    if (fd < 0) { fprintf(stderr, "SKIP: no service on %s:%d\n", host, port); exit(77); }
    close(fd);
}
```

## Driving the binary under test
```c
pid_t pid = fork();
if (pid == 0) {
    int out = open(out_path, O_WRONLY | O_CREAT | O_TRUNC, 0600);
    dup2(out, STDOUT_FILENO); dup2(out, STDERR_FILENO); close(out);
    execl(BIN_UNDER_TEST, "prog", "--config", cfg, (char *) NULL);
    _exit(127);                            /* exec failed, not the program */
}
int status = 0; if (!wait_deadline(pid, 10000, &status))  /* SIGTERM, then SIGKILL after 1 s */
    cr_fail("timeout: pid %d alive, log %s", pid, out_path);
cr_assert_eq(WEXITSTATUS(status), 0);      /* documented exit-code contract */
```
- Assert on the exit-code contract (0 ok, 1 usage, 2 config error) and on files produced, never on log wording (see c-logging-and-diagnostics).
- Shutdown paths: `kill(pid, SIGTERM)`, then assert the status and that the pid file and socket were removed; cover `SIGINT` and `SIGHUP` the same way (c-processes-and-signals). A script-level smoke test may use `timeout 10 ./prog --self-test >out.log 2>err.log`, but `popen` cannot report a signal-killed child, so use the C driver to signal mid-run.

## Determinism
| Source of drift | Fix |
|---|---|
| Random input | seed from `getenv("SEED")`, print it every run, accept `-s <seed>` to replay |
| Time zone, locale, readdir order | `TZ=UTC LC_ALL=C` in the test environment; sort directory listings |
| Wall-clock sleeps | poll the condition against a `CLOCK_MONOTONIC` deadline instead |
| Network | loopback only; a test that needs the public internet is not a test |
| Retry loops | retry only for readiness (port open, pid file present); `for (i = 0; i < 3; i++) assert(ready())` is a hidden flake |

## Reading a failure
- Print before asserting: temp dir, port, seed, child pid, captured stream paths; point `TMPDIR` at a directory CI uploads so artifacts survive the runner.
- Put the reproduction command in the failure message (`SEED=1234 ctest -L integration --output-on-failure -R it_client_server`); a failure that cannot be reproduced from the printed seed and artifacts is a bug in the test, not in the code under test.

## Rules
- Never let an integration test write to the source or build tree, and never let it depend on another test's files, ports, database rows or execution order.
- Never sleep a fixed time to "let it start"; poll with a deadline and fail with a reason.
- Never fail because an optional service is down — skip with exit 77 and a printed reason.
- Never swap a real component for a double here; needing a double means the test belongs in c-mocking-and-test-doubles.
- Never start containers or install services from the test binary — CI brings the service, the test only probes it (c-ci-cd).
- Run this suite under the sanitizer flags from c-sanitizers-and-runtime-checks at least once per CI run; races only appear across real process boundaries.

## Done when
- `ctest -L integration --output-on-failure` builds and runs every integration test and `ctest -LE integration` still runs the unit suite in seconds.
- Each test creates its own temp dir, port and database or file prefix and removes them in teardown, including on failure.
- The suite passes twice back-to-back and in reverse order with identical results, and with a required dependency stopped it reports SKIP with a reason instead of FAIL.
- Every failure message contains the temp dir path, the seed and the captured log paths.
