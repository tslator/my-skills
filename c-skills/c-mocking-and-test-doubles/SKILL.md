---
name: c-mocking-and-test-doubles
description: Use when substituting dependencies in C tests. Covers function-pointer seams, link-time stubs and fakes, linker --wrap, CMock and Fakes, fake hardware and clock sources, teardown and reset discipline. Not for overall test structure (see c-unit-testing), service-level and container fakes (see c-integration-testing), hardware simulators (see c-embedded-testing).
---

# Mocking and Test Doubles

## Scope
In: replacing a dependency for the duration of one test — seams, stubs, fakes, spies, and
the reset discipline that keeps them honest.
Out (see other skills): test structure and framework choice → c-unit-testing, real services
and containers → c-integration-testing, hardware simulators and rigs → c-embedded-testing,
fault injection for error paths → c-error-handling.

## Workflow
1. **Prefer no double at all.** A pure function over plain data needs nothing. Add a double
   only for a real boundary: time, randomness, the file system, the network, hardware, or a
   library you do not control.
2. **Choose the cheapest seam that works** (table below). A struct of function pointers you
   pass in is cheaper to reason about than a linker trick.
3. **Make the double observable, not just present.** Record calls and arguments so the test
   asserts on behaviour ("the retry happened twice with a 1 s delay"), not on existence.
4. **Reset every double in teardown.** A double that leaks state into the next test is the
   classic "passes alone, fails in the suite" bug.
5. **Keep production code free of test branches.** `#ifdef UNIT_TEST` inside the function
   under test means the shipped code is not the tested code; move the branch into the seam.
6. **Verify**: the test must fail if the double is removed, and must fail with a clear message
   when the dependency is called with the wrong arguments.

## Seam options
| Situation | Mechanism | Cost |
|---|---|---|
| Dependency is a library you call through a header | struct of function pointers in a context argument | explicit, easy to fake, one indirection |
| Small set of global functions (clock, random, flash write) | weak symbols overridden by the test, or `-Wl,--wrap=func` | no production change, but the link graph gets clever |
| C code with a vtable-like interface table | replace the table pointer in the test | idiomatic, testable |
| Generated doubles from headers | CMock (Unity), Fakes for CMake | boilerplate-free, but generated code must be reviewed |
| Whole external process or service | real process or container | not a double — see c-integration-testing |

```c
/* The seam: the module receives its dependencies instead of reaching for them. */
typedef struct {
    int   (*send)(void *ctx, const uint8_t *buf, size_t len);
    int64_t (*now_ms)(void *ctx);
    void   *ctx;
} transport;

int session_run(const transport *t, const uint8_t *frame, size_t len);
```
Production passes the real functions; the test passes `fake_send` and `fake_now`. No linker
magic, no global state, and the header documents the dependency.

## Link-time substitution
```makefile
# Replace only what you must; the list is documentation of the boundary.
LDFLAGS += -Wl,--wrap=flash_write -Wl,--wrap=abort
# in the test file:
int __wrap_flash_write(uint32_t addr, const void *src, size_t len) { ... }
void __real_flash_write(uint32_t, const void *, size_t);   /* call-through for a spy */
```
Use `--wrap` when the dependency is called by many translation units and threading a context
pointer through them is a larger change than the test is worth. It cannot wrap a call the
compiler inlines, so build the library under test with `-fno-inline-functions-called-once`
or accept the surprise. Wrapping `malloc` or `abort` is legitimate for fault-injection tests
and must be listed explicitly, never applied globally.

## Fakes worth writing
- **Clock**: a counter the test advances explicitly (`fake_now_ms += 1000`). Never sleep in a
  test; a fake clock turns a timeout test into a microsecond test.
- **Random**: a seeded PRNG with a fixed sequence, so a property test reproduces exactly.
- **Storage**: an in-memory byte map keyed by address, with a `fail_after_n_writes` knob to
  exercise power-loss and error paths (see c-error-handling).
- **Transport**: a queue of canned inbound frames plus a recorded outbound list, so a
  protocol exchange is asserted as a transcript.
- **Hardware register file**: a struct that mirrors the peripheral layout so driver logic
  runs on the host; the real driver header must be the single source of the layout.

## Rules
- Never mock the unit under test; a test that verifies a mock verifies nothing.
- Never mock a value type or a pure function — call the real one.
- Never leave a double installed after teardown; reset it in the same fixture that installs
  it, and assert the reset happened when a leak has bitten before.
- Never let a double grow production behaviour (retry logic, caching) that only exists in
  the fake; that is where fake-passing, real-failing bugs live.
- Never use a test-only `#ifdef` branch inside a function body; move the variation to a seam.
- Never wrap more symbols than the test needs, and never wrap a symbol the compiler inlines
  without disabling that inlining for the library build.

## Done when
- Every double is reset by the fixture that installed it, and the suite passes in reversed
  order.
- Each double records calls, and at least one test asserts on the recorded transcript.
- No `#ifdef` test-only branch remains inside a function under test.
- Removing a double from a test makes that test fail for a stated reason.
