---
name: python-unit-testing
description: Use when testing individual Python functions and classes with isolated dependencies. Covers pytest structure, parametrization, coverage policy, property-based testing with hypothesis, and test organization. Not for test doubles and data factories (see python-test-fixtures-and-mocking), cross-component tests (see python-integration-testing), pipeline execution (see python-ci-cd), or MicroPython target/evidence strategy (see python-micropython-testing).
---

# Python Unit Testing

## Scope
In: pytest structure and selection, parametrization, coverage policy, property-based testing, test layout and naming.
Out (see other skills): test doubles, mocks, data factories → python-test-fixtures-and-mocking; tests spanning multiple components or real services → python-integration-testing; running tests in pipelines → python-ci-cd; MicroPython host/device evidence boundaries → python-micropython-testing.

## Workflow
1. **Detect the runtime and runner.** pytest is the default for CPython.
   If behavior also claims MicroPython firmware or hardware compatibility,
   route that evidence plan to python-micropython-testing. If the repo already
   uses unittest-style tests, extend them in place — never migrate solely for
   this work.
2. **Choose the layout.** Default: `tests/` mirroring the package tree (`tests/core/test_pricing.py` for `mypkg/core/pricing.py`). Colocated `tests/` inside the package only when the project is a data project or ships tests in the distribution.
3. **Write one behavior per test** — Arrange/Act/Assert, name states the behavior (`test_discount_ignored_below_minimum`), never numbered or scenario-scripted names.
4. **Parametrize instead of duplicating.** One test function per behavior, cases as data:
   ```python
   @pytest.mark.parametrize(
       ("price", "expected"),
       [(10.0, 9.0), (5.0, 5.0)],
       ids=["above-minimum", "below-minimum"],
   )
   def test_discount(price, expected): ...
   ```
   Always give `ids` when cases aren't self-describing.
5. **Split fast from slow with markers.** Everything unmarked is a unit test and must stay fast; anything touching a real service is `@pytest.mark.integration` (owned by python-integration-testing). Run the unit set with `pytest -m "not integration"`.
6. **Set a coverage ratchet.** Report coverage on every run; enforce a threshold that only ever moves up. Treat gaps as a diagnostic list, not a quota to pad.
7. **Add property-based tests with hypothesis** for pure logic with invariants (parsers, encoders, arithmetic, sort/merge). Keep `@given` strategies derived from the input domain, pin known regressions with `.example()`, and bound `max_examples` in CI settings.
8. **Verify**: `pytest -m "not integration"` is green in random order in under ~10s and coverage is at or above the recorded threshold.

## Configuration
```toml
# pyproject.toml
[tool.pytest.ini_options]
addopts = "--cov=mypkg --cov-report=term-missing --cov-fail-under=85"
markers = ["integration: cross-component tests (see python-integration-testing)"]

[tool.coverage.run]
branch = true
source = ["src/mypkg"]
```
Install `pytest-randomly` in the dev group so every run shuffles test order; if the suite fails, fix the ordering dependency — it is a bug, not setup.

## Choosing the test style
| Situation | Style |
|---|---|
| A few meaningful edge cases | single test with `parametrize` |
| Input domain is broad, logic is pure | hypothesis `@given` |
| Behavior depends on collaborator state | not a unit test → python-test-fixtures-and-mocking or python-integration-testing |

## Test strategy stance
When a design document (or a fresh feature) needs its testing approach decided:
- **Don't chase 100% coverage at all costs.** During exploratory/MVP work, finish a basic version first so the feature can be evaluated; raise the ratchet once the design settles. Coverage is a diagnostic list, not a quota.
- **Adopt the tester's mindset:** design interfaces so the happy flow is the easy call and edge cases are handled by construction (closed `Enum`/`Literal` inputs instead of free strings — see python-type-annotations). Every piece of code can break something; untested edge cases are design gaps, not just test gaps.
- **Write tests assuming the code will change.** Assert on behavior and public contracts, not internals, so refactors don't rewrite the suite. Assume any line may be thrown away; don't over-invest test scaffolding in provisional code.

## Rules
- Unit tests never touch the network, real databases, the wall clock, or `time.sleep`; inject clocks and randomness instead.
- No ordering dependencies: the suite must pass under `pytest-randomly`.
- Every `pytest.raises` block asserts on the exception message or code, not just the type.
- The coverage threshold is a ratchet: never lower it to make CI pass; fix the tests or record an explicit exception on the issue.
- Hypothesis tests in CI use a bounded profile (e.g. `max_examples=100`); full runs stay local.

## Done when
- `pytest -m "not integration"` passes in random order within the time budget (~10s).
- Coverage is at or above the recorded threshold and the number is written in the config.
- All parametrized cases carry ids or are self-describing; hypothesis tests bound their example count.
- README or CONTRIBUTING states the one command that runs the unit suite.
