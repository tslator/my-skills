# Python skill routing

Use these tables when a request could match more than one skill in an
overlapping cluster. Each row names the skill that owns the concern. The
"Not for" clauses in each skill's description point to the same owners.

## Testing

| If the task is…                                            | Use                                  |
| ---------------------------------------------------------- | ------------------------------------ |
| Testing one function or class with isolated dependencies   | python-unit-testing                  |
| Testing components together with real databases or services | python-integration-testing         |
| Building test data, fixtures, or substituting dependencies | python-test-fixtures-and-mocking     |
| Writing Given/When/Then scenarios as executable specs      | python-behavior-driven-development   |
| Diagnosing a failing test or unexpected behavior           | python-debugging                     |
| Running tests in a pipeline                                | python-ci-cd                         |

## Concurrency and background work

| If the task is…                                                 | Use                             |
| --------------------------------------------------------------- | ------------------------------- |
| Concurrent I/O inside one process with asyncio                  | python-async-programming        |
| CPU-bound work with threads or processes                        | python-parallel-processing      |
| Queued, scheduled, or long-running work that outlives a request | python-background-jobs          |
| Producing or consuming events through a broker                  | python-messaging-and-events     |
| Bidirectional or streaming client connections (WebSocket, SSE)  | python-real-time-communication  |
| Choosing what to optimize before changing any concurrency model | python-performance-optimization |

## Deployment and configuration

| If the task is…                                                  | Use                                |
| ---------------------------------------------------------------- | ---------------------------------- |
| Settings, environment variables, or layered config files         | python-configuration-management    |
| Process management, containers, health checks, runtime contract  | python-deployment                  |
| Automating builds, quality gates, and release jobs in pipelines  | python-ci-cd                       |
| Building or publishing a package                                 | python-packaging-and-distribution  |
| Storing, injecting, or rotating secrets                          | python-application-security        |
| Configuring ruff, black, or other quality tools                  | python-code-quality                |

Rule of thumb: configuration decides what the app reads at startup;
deployment decides where and how the process runs.

## MicroPython and embedded Python

| If the task is…                                                   | Use                                |
| ----------------------------------------------------------------- | ---------------------------------- |
| MicroPython language/runtime compatibility, dependencies, or heap | python-micropython                 |
| `machine` APIs, pin mapping, wiring, or peripheral protocols      | python-micropython-peripherals     |
| Ticks, IRQs, shared state, `schedule`, or MicroPython `asyncio`    | python-micropython-concurrency     |
| Firmware, flashing, REPL, boot/reset, device files, or cleanup    | python-micropython-device-workflow |
| Host/device test boundaries, fault injection, or target evidence  | python-micropython-testing         |
| MicroPython network, socket, stream, or TLS behavior              | python-micropython-networking      |
| CPython on a single-board Linux computer                           | python-project-setup               |
| Host-side pytest design with no device claim                       | python-unit-testing                 |
| CPython asyncio with normal process/runtime assumptions            | python-async-programming            |

MicroPython is a target runtime, not a smaller installation of CPython.
CircuitPython is a separate implementation with a separate API ecosystem and
is outside these routes. C/C++ firmware and native firmware extensions also
belong to their subject areas; do not add cross-area `Depends-on` edges.
