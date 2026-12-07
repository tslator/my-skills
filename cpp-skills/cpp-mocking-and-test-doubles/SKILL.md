---
name: cpp-mocking-and-test-doubles
description: Use when substituting dependencies in C++ tests with fakes, stubs, and mocks. Covers interface seams, hand-written fakes versus GoogleMock, dependency injection for testability, over-mocking hazards, fake clocks and transports. Not for seam design in legacy code (see cpp-legacy-modernization), test structure (see cpp-unit-testing), service-level fakes (see cpp-integration-testing).
---

# C++ Mocking and Test Doubles

## Scope
In: choosing a seam in new code, deciding between hand-written fakes and GoogleMock, constructor injection for testability, fake clocks, transports, and filesystems, and detecting or repairing over-mocked tests.
Out (see other skills): seams in code you cannot refactor → cpp-legacy-modernization; what a test asserts and its structure → cpp-unit-testing; process-level and service-level fakes → cpp-integration-testing; interface design itself → cpp-api-and-library-design; ownership across the seam → cpp-raii-and-ownership; framework choice → cpp-test-frameworks.

## Workflow
1. **Classify each dependency** before writing any double (see Choosing the double). Pure functions and value types need no double — call them directly.
2. **Prefer a hand-written fake over a mock** whenever the collaborator holds state or exposes three or fewer methods. A fake implements the contract; a mock only records calls.
3. **Inject through the constructor** — a reference for borrowed collaborators, `std::unique_ptr` for owned ones. In new code never use link seams, `#define` substitution, or mutable global singletons.
4. **Write fakes as behavior, not call logs**: a fake clock advances only when the test advances it; a fake transport replays queued replies and records requests for later assertions.
5. **Use GoogleMock when the contract is interaction** — argument values, call counts, ordering — or when the interface is too wide to fake cheaply. Set strictness explicitly per test; the default naggy mode buries real failures in warnings.
6. **Audit for over-mocking** after the suite is green (see Over-mocking triage): a behavior-preserving refactor must not break any test.
7. **Verify**: production code compiles against the seam only (no test-only virtuals or hooks in shipped headers), every double lives under `tests/` or a test-support target, and deliberately breaking one expectation makes the test fail.

## Choosing the double
| Dependency shape | Use | Why |
|---|---|---|
| Clock or timer | fake clock with manual `now()` and `advance()` | real time makes tests slow or flaky |
| Network or serial transport | fake with queued replies and recorded requests | deterministic, injects failures |
| Storage or repository (few methods, stateful) | hand-written fake | state is cheap to model, resists refactors |
| Wide interface used by one test | GoogleMock | faking twelve methods for one assertion wastes effort |
| Interaction contract (retry exactly twice, close once) | GoogleMock | the assertion is the call sequence itself |
| Concrete class you do not own | wrap in a thin interface you do own, double the interface | never mock a concrete class |
| Free function or static | make it injectable (`std::function` parameter) or leave it real | needing to mock a static means the seam is wrong |

## GoogleMock usage
```cpp
class MockTransport : public Transport {          // double the interface, never the concrete class
public:
  MOCK_METHOD(void, send, (std::string_view msg), (override));
  MOCK_METHOD((Result<std::string, Error>), read, (Duration t), (override));  // parenthesize comma types
};

StrictMock<MockTransport> transport;              // explicit strictness; NiceMock only for deliberate slack
EXPECT_CALL(transport, send("ping")).Times(2);
EXPECT_CALL(transport, read(_)).WillOnce(Return("pong"));
```
```cpp
class FakeClock : public Clock {                  // behavior, not a call log
public:
  TimePoint now() const override { return now_; }
  void advance(Duration d) { now_ += d; }
private:
  TimePoint now_{};
};
```
Never read the wall clock, a socket, or a file inside a fake; a fake that touches the OS is an integration test leaking in → cpp-integration-testing.

## Over-mocking triage
| Symptom | Diagnosis | Fix |
|---|---|---|
| `EXPECT_CALL` on an internal helper's call count | test asserts the implementation | delete the expectation; assert the observable outcome |
| A behavior-preserving refactor breaks many tests | mocks encode the private call graph | replace mocks with one fake per collaborator |
| Fake stores `calls_` vectors nothing reads | mock-shaped fake | delete the recording, keep the behavior |
| Test needs eight `ON_CALL` defaults to construct the SUT | collaborator interface is too chatty | narrow the interface → cpp-api-and-library-design |

## Rules
- Never mock a concrete class or a class you do not own; double a narrow interface the production code already depends on.
- Never introduce a seam wider than the use case: if the system under test uses two of ten methods, the interface it sees exposes two.
- Never use real time, real sockets, real files, or randomness inside a double.
- Never place a double, mock, or test-only hook in a shipped header or library; test-support code is a separate target.
- Prefer `StrictMock` in new GoogleMock tests; downgrade to `NiceMock` only where an ignored call is intentional and commented.
- Prefer fakes over mocks for any collaborator reused by more than one test file; the fake amortizes, the mock does not.

## Done when
- Every double type is defined under `tests/` or a test-support target and appears in no installed or exported header.
- Production classes name interfaces or template parameters, never concrete collaborator classes, at each seam.
- Grepping the test tree for wall-clock calls (`system_clock::now`, `steady_clock::now`) matches only the fake clock implementation.
- A behavior-preserving refactor of one system under test leaves the whole suite green (over-mocking check performed once per seam).
- Temporarily violating one mock expectation or fake behavior makes exactly the tests covering it fail.
