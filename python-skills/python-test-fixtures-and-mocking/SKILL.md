---
name: python-test-fixtures-and-mocking
description: Use when preparing test data or substituting dependencies in tests; reference skill for test doubles. Covers pytest fixtures, factory_boy and data factories, unittest.mock, freezegun. Not for overall test structure and coverage (see python-unit-testing), service-level fakes (see python-integration-testing).
---

# Python Test Fixtures and Mocking

## Scope
In: pytest fixture design, data factories, test doubles (stubs/spies/mocks), time control in tests.
Out (see other skills): test structure, selection, coverage → python-unit-testing; service-level and transport fakes → python-integration-testing.

## Workflow
1. **Fixtures: small, single-purpose, nearest-scope.** Function scope is the default; session scope only for expensive immutable setup. Compose fixtures from fixtures; tests never call a fixture function directly. Shared fixtures live in the closest useful `conftest.py`, not a global catch-all.
2. **Use parametrized fixtures** (`params=[...]`) when the entire test body is identical across variants; plain `parametrize` when only an input changes.
3. **Build structured test data with factories** (factory_boy for SQLAlchemy/Django models; plain factory functions for dataclasses). Declare only the fields the test reads — the factory fills the boring rest; sequences guarantee uniqueness; override per test with explicit kwargs.
4. **Climb the double ladder only as far as needed** (table below). When a dependency has a `Protocol`, a hand-written fake class that fails loudly usually beats `MagicMock`, which silently answers anything.
5. **Patch where it is looked up, not where it is defined** (see example), with pytest-mock's `mocker` fixture — no manual `start/stop`. Assert on a call only when the call itself is the contract; otherwise assert on the outcome.
6. **Never mock the unit under test** — a test that mocks its own subject verifies its own scaffolding.
7. **Control time with freezegun** (`freeze_time`) at test scope; where the design allows, inject a clock instead so nothing needs freezing (see python-language-practices).
8. **Verify**: the suite passes under `pytest-randomly`, and replacing any single double with the real dependency breaks only the tests that legitimately need it.

## Test double ladder
| Rung | Use when |
|---|---|
| Real object | it's cheap and deterministic — always first choice |
| Stub (canned return) | you only need a value back |
| Hand-written fake | dependency has a Protocol; you want loud failure |
| Spy | the call/args are part of the contract |
| `MagicMock` | interface is wide and only a slice is touched |

## Patch target
```python
# module_under.py:  from mypkg.clock import now
def test_expiry(mocker):
    # WRONG: mypkg.clock.now — the module_under already bound its own name
    fake = mocker.patch("module_under.now", return_value=FROZEN)
```

## Factory example
```python
class OrderFactory(DataFactory):          # factory_boy
    class Meta:
        model = Order
    sku = Sequence(lambda n: f"SKU-{n}")
    price = Decimal("10.00")

order = OrderFactory(price=Decimal("0.01"))   # test overrides only what it reads
```

## Rules
- No `MagicMock` of the unit under test; no patching more attributes than the test exercises.
- Patch targets are the use site; verify by reading the import block of the patched module.
- No session-scoped mutable fixtures; session scope means immutable or reset-per-test.
- Structured test data comes from factories, not copy-pasted literal dicts.
- freezegun appears only in tests; production code takes injected clocks.

## Done when
- All structured test data in the diff comes from factories with per-test overrides.
- Every patch target matches the use-site import; all patching goes through pytest-mock.
- No mock of the subject under test; each double sits on its lowest sufficient ladder rung.
- Suite is green under random test order.
