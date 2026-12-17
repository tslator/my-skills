---
name: arch-ports-adapters
description: Use when application policy must be separated from external mechanisms (hardware, OS, storage) for independent testing or replacement. Covers identifying the application core and dependency direction, classifying driving and driven ports, port contract checklists (units, timing, faults, ownership, context), binding-mechanism choice, composition-root wiring, and verification levels. Not for drawing the view (see arch-layered-ports-adapters), C and C++ binding mechanics (see c-design-patterns, cpp-design-patterns), auditing code against the model (see arch-validate-implementation-evidence).
---

# Apply Ports and Adapters

Separate application policy from the technologies that call it or serve
it. The defining property is dependency direction: adapters depend on
application-owned contracts; policy depends on no concrete adapter.
Runtime calls may flow outward while source dependencies point inward.

## Scope
In: deciding whether the pattern pays off, identifying the core,
classifying driving and driven interactions, specifying port contracts,
choosing a binding, wiring composition outside the core, verification
planning.
Out (see other skills): drawing the view → arch-layered-ports-adapters;
C callback mechanics → c-design-patterns; C++ interface and DI mechanics →
cpp-design-patterns, cpp-object-oriented-design; test doubles →
c-mocking-and-test-doubles, cpp-mocking-and-test-doubles; host-buildable
split → c-embedded-testing; domain modeling → arch-domain-driven-design;
safety evidence → c-functional-safety.

## Workflow
1. **Inspect evidence first**: requirements, source, build settings, tests.
   Never invent identifiers, timing bounds, hardware capabilities, or vendor
   APIs; separate confirmed facts, assumptions, and unresolved questions.
2. **Decide whether it applies**: use it when isolating policy materially
   improves testability, hardware substitution, variants, or separation.
   Keep it lightweight when software is very small or coupled to one
   mechanism; abstract selectively, never wrap every register or function.
3. **Locate the core**: list decisions, invariants, state transitions, and
   algorithms; it must compile without vendor or RTOS headers.
4. **Classify interactions**: driving ports expose behavior to callers
   (command, sample, control step); driven ports name capabilities the core
   needs (measurement, actuator, clock, storage). Classify by initiator, not
   data direction; an ISR is a driving adapter only if it invokes behavior.
5. **Specify each port contract** (checklist below); prefer application-
   level contracts over mirrors of vendor registers or handles.
6. **Choose the simplest binding** that meets requirements (table below);
   route language mechanics to the owning skill.
7. **Wire outside the core**: a composition root selects and connects the
   concrete adapters at startup, preserving required initialization order;
   the core never selects or constructs adapters.
8. **Change incrementally**: preserve specified behavior; ask when missing
   information affects correctness or safety (safe state, scheduler model,
   fault-recovery policy) instead of silently choosing one.
9. **Verify and report**: run core tests against contract-faithful fakes;
   list adapter-integration and target verification still owed; report
   what was proposed, implemented, compiled, tested, and target-verified.

## Port contract checklist
For each port, define the applicable parts:
- Inputs, outputs, units, ranges, invalid-value handling.
- Meaning of success, failure, partial completion, unavailable data.
- Blocking behavior, execution context (ISR vs task vs serialized),
  concurrency restrictions.
- Timing guarantees, deadlines, sample age, timeout behavior.
- Ownership, object and buffer lifetime, allocation constraints.
- Initialization, shutdown, permitted call order; side effects, retries,
  repeated-call semantics.

Preserve physical semantics: never hide actuator saturation, stale
measurements, calibration status, or device faults that affect decisions.

## Binding choices

| Mechanism | Prefer when | Watch for |
|---|---|---|
| Function-pointer table + context | multiple instances or runtime selection | validate required callbacks at a defined boundary |
| Link-time substitution | one implementation per firmware image | composition moves into build configuration |
| Abstract interface (C++) | runtime polymorphism is acceptable | virtual cost, destruction semantics, stored-reference lifetime |
| Template / static binding | overhead must be provably bounded | inlining is not guaranteed; code bloat |

No heap allocation, virtual dispatch, exceptions, or RTTI is required by
the pattern; each is a separate project choice.

## Real-time constraints
- Never call a blocking adapter from a context that cannot block; state
  where each callback runs.
- When queues exist, specify ordering, capacity, overflow, and backpressure.
- Make time an explicit dependency; distinguish monotonic elapsed from
  civil time; specify rollover comparison rules.
- An adapter needs no queue, thread, or extra copy unless the system
  requires one; an interface does not create thread safety or determinism.

## Verification levels

| Level | Evidence sought |
|---|---|
| Core unit tests | rules, boundaries, startup, faults, recovery via deterministic fakes |
| Port contract tests | implementations satisfy shared status and timing semantics |
| Adapter integration | correct translation to real drivers, OS, or protocols |
| Target/system tests | scheduling, interrupts, resource limits, end-to-end timing |

Fakes must model the documented contract, not return convenient values.
Host tests never prove target timing or electrical behavior.

## Rules
- Never let vendor types or RTOS handles leak into application contracts.
- Never create a port per driver method without an application rationale.
- Never let the core select or construct concrete adapters, or bypass
  injected dependencies with hidden globals or singletons.
- Never duplicate business rules across hardware and fake adapters.
- Never claim zero overhead, portability, safety, or coverage without
  evidence; compile success is not target verification.
- Ports and Adapters is not a functional-safety solution; an off request
  does not prove the actuator is off.

## Done when
- Application policy is identifiable and compiles without concrete
  external technology.
- Every interaction is classified driving or driven; each port has a
  written contract covering behavior, timing, faults, ownership, context.
- Adapters translate without duplicating policy; composition is explicit
  with stated startup ordering; core tests cover boundaries, states, and
  failure paths, with adapter and target verification obligations listed.
- The report distinguishes proposed, implemented, compiled, tested, and
  target-verified work, with assumptions visible.
