---
name: python-behavior-driven-development
description: Use when writing or running behavior-driven (BDD) scenarios as executable specifications. Covers Given/When/Then scenario design, ubiquitous language, discovery-instancing-formulation workflow, scenario hygiene, feature files and step definitions, runner selection (pytest-bdd, behave, Cucumber family). Not for unit test structure (see python-unit-testing), test doubles and data factories (see python-test-fixtures-and-mocking), cross-component test infrastructure (see python-integration-testing), pipeline execution (see python-ci-cd).
---

# Behavior-Driven Development

## Scope
In: Given/When/Then scenario design, ubiquitous language, discovery → instancing → formulation workflow, feature files and step definitions, scenario hygiene, BDD runner selection and mechanics.
Out (see other skills): unit test structure and coverage → python-unit-testing; fixtures, mocks, data factories → python-test-fixtures-and-mocking; containers, service fakes, cross-component infrastructure → python-integration-testing; running suites in pipelines → python-ci-cd.

## Workflow
1. **Discover the behavior.** Hold a three-amigos conversation (domain expert, developer, tester) and collect concrete stakeholder examples — real numbers, real names, not abstractions. Record the terms as ubiquitous language and reuse them verbatim everywhere; scenarios, step definitions, and code all speak the same vocabulary.
2. **Write the scenario.** Phrase each example as Given (context) / When (single event) / Then (observable outcome) in a feature file. Write from the stakeholder's viewpoint: describe what the system does, never which button, endpoint, or function implements it.
3. **Choose the runner** per the decision table below — match the language and toolchain of the system under test before picking a tool.
4. **Instance the scenario.** Write one step definition per step phrase, keeping steps thin: they arrange and call the domain, they do not contain business logic. Reuse existing fixtures/factories (see python-test-fixtures-and-mocking) rather than re-implementing setup.
5. **Formulate and verify.** Run the scenarios; every step must be defined and passing, with no pending or undefined steps left. Re-read each scenario against the hygiene rules below; a scenario that needs "and then also" describes two behaviors.

## Choosing the BDD runner
| System under test | Runner | Notes |
|---|---|---|
| Python | pytest-bdd (preferred) or behave | pytest-bdd reuses pytest fixtures and plugins (see python-test-fixtures-and-mocking); behave suits standalone feature-file-first projects |
| JVM | Cucumber-JVM | Gradle/Maven native reporting |
| JS/TS | Cucumber.js | npm ecosystem |
| .NET | Reqnroll (SpecFlow successor) | |
| polyglot or keyword-driven | Gauge, Robot Framework | |

Decision rules:
- **Never introduce a second language just to get a BDD tool.** The practice transcends the implementation language; run scenarios in the toolchain of the system under test.
- In Python repos default to pytest-bdd so scenarios share fixtures, markers, and config with the unit suite; choose behave only when the team wants feature files as the primary project artifact.
- Decide explicitly whether scenarios are **executable tests** or **documentation-only specs**. Spec-only projects still write Gherkin as a shared language, but then say which skill owns the executable checks (usually python-unit-testing).
- Check CI reporting fit before committing to a runner (JSON/JUnit output, rerun support) — pipeline wiring is owned by python-ci-cd.

## Scenario hygiene
- **One behavior per scenario.** Split on "and" in the When or Then; use example tables (Scenario Outline / Scenario Template) to vary data instead of cloning scenarios.
- **No coupling to internals.** Steps describe user- or domain-observable outcomes; never DOM ids, HTTP verbs, or database rows unless the database is part of the agreed language.
- **Background discipline.** Background holds only setup shared by *every* scenario in the feature; anything conditional belongs in the scenario itself.
- **Living documentation.** Keep feature names, tags, and scenario titles traceable to the requirement or user story they express; delete or update stale scenarios in the same change that changes the behavior.

## Runner mechanics
Feature file (Gherkin is the shared syntax across runners):
```gherkin
# features/discount.feature
Feature: Order discounts
  Scenario: Discount above minimum
    Given a cart total of $100.00
    When the discount policy is applied
    Then the total is $90.00
```
pytest-bdd binds the same file to pytest fixtures:
```python
# tests/test_discount.py
from pytest_bdd import given, scenarios, then

scenarios("../features/discount.feature")

@given("a cart total of $100.00")
def cart():
    return {"total": 100.00}

@then("the total is $90.00")
def total_is(cart):
    assert cart["total"] == 90.00
```
behave puts steps in `features/steps/*.py` and runs with `behave`; pytest-bdd runs under plain `pytest`. Both support hooks (`before_feature`/`before_scenario` in behave, `pytest` fixtures and `before_scenario` marks in pytest-bdd) and tags (`@wip`, `@slow`) for selective runs. Pending or undefined steps must fail the run, never skip silently — configure `--strict` (behave) / `pytest-bdd`'s default strictness so unfinished work is red. Emit machine-readable reports (JUnit XML or the runner's JSON output) for CI aggregation (see python-ci-cd).

## Rules
- Never write a step that names UI elements, endpoints, or internal functions; steps speak the ubiquitous language only.
- Never leave a scenario with pending or undefined steps merged; implement it or remove the scenario.
- Never run a second BDD runner alongside one already chosen for the repo; one runner per language/toolchain.
- Prefer concrete example data (real amounts, dates, names) over placeholders like "valid input".
- Prefer thin step definitions that delegate to the domain layer; business logic never lives in step files.
- Never rewrite agreed ubiquitous-language terms to match code renames; rename the language deliberately with the stakeholders.

## Done when
- Every feature file's scenarios run green with zero pending/undefined steps under the chosen runner.
- Each scenario states one behavior; multi-case behavior uses an example table.
- Step definitions contain no business logic and reuse existing fixtures/factories where present.
- The runner choice (and whether scenarios are executable vs. documentation-only) is recorded in the repo docs, and CI consumes its report format.
