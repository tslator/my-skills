---
name: dotnet-test-strategy
description: Use when deciding what to test and at which level in a .NET system. Covers unit, integration, and end-to-end testing mix, risk, feedback cost, and determinism. Not for ASP.NET Core integration test harness implementation (see dotnet-test-integration-webapplicationfactory).
---

# .NET Testing Strategy

## Scope
In: choosing test levels and allocating effort to maximize useful confidence.
Out (see other skills): ASP.NET Core test-server and WebApplicationFactory mechanics → dotnet-test-integration-webapplicationfactory.

## Workflow
1. **Start from risk.** Identify business-critical behavior, external boundaries, change frequency, and failure consequences.
2. **Choose the smallest faithful test.** Test domain decisions at the unit boundary; test framework, database, and service integration with real or representative components when that integration is the risk.
3. **Add end-to-end coverage selectively.** Reserve UI/system tests for critical user journeys and deployment-level behavior that lower tests cannot establish.
4. **Set feedback goals.** Keep the common local suite fast and deterministic; isolate slower or environment-dependent checks into explicit groups.
5. **Review confidence, not counts.** For each important requirement, identify which test would fail if it regressed.
6. **Verify maintainability.** Remove tests that duplicate behavior checks or fail on harmless implementation changes.

## Test-level guide
| Test level | Best fit | Main trade-off |
|---|---|---|
| Unit / component | Domain rules, pure logic, deterministic transformations | Can miss wiring and provider behavior. |
| Integration | Data access, HTTP endpoints, serialization, service wiring, external contracts | Slower and needs isolation/cleanup. |
| End-to-end | A small set of high-value journeys through deployed components | Expensive, slower to diagnose, and more fragile. |

- Use the pyramid as a cost/feedback heuristic, not a mandatory ratio. A system's boundaries and test infrastructure determine the useful mix.
- Test observable behavior and contracts rather than private methods or exact implementation steps.
- Prefer a real database in tests when SQL translation, constraints, transactions, or provider behavior are the risk.
- Use mocks or fakes at true boundaries; avoid mocking a library or ORM in a way that bypasses the behavior under test.
- Test nondeterministic inputs through explicit seams for time, randomness, concurrency, and external responses.
- Coverage can reveal untested code, but a percentage alone does not demonstrate meaningful assertions or regression protection.

## Prioritization
- Protect high-impact business invariants and money/data-loss paths first.
- Add integration tests where configuration, DI wiring, serialization, database behavior, or network contracts can fail independently of unit logic.
- Keep smoke/e2e coverage small enough to run reliably and explain failures.
- Treat flaky tests as defects in the test system; do not normalize retries that conceal nondeterminism.
- When fixing a production bug, add a test at the lowest level that reproduces the cause and a higher-level test when integration was part of the failure.

## Rules
- Never equate code coverage with correctness.
- Never test private implementation details when a public behavior assertion is available.
- Never use an in-memory substitute without checking whether it reproduces the behavior that matters.
- Never rely on test order or shared mutable state.
- Do not maximize unit-test counts at the expense of important boundary tests.

## Done when
- Each critical risk maps to at least one purposeful test.
- Test levels are chosen by fidelity, speed, and failure impact.
- Slow tests are isolated and deterministic.
- Important external boundaries are exercised realistically.
- Test output gives actionable failure information.

## Sources
- [Test Pyramid](https://martinfowler.com/bliki/TestPyramid.html)
- [Integration tests in ASP.NET Core](https://learn.microsoft.com/en-us/aspnet/core/test/integration-tests?view=aspnetcore-10.0)
- [Testing in .NET](https://learn.microsoft.com/en-us/dotnet/core/testing/)

Last verified: .NET 10 / ASP.NET Core 10, 2026-12-23.
