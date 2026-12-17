# Ports and Adapters: Reference for Developing an AI Agent Skill

## 1. Purpose and scope

This document is source material for an AI agent that will develop a reusable skill for applying Ports and Adapters architecture. It describes the pattern, decision rules, embedded-system concerns, implementation guidance, and acceptance criteria. It is a reference document, not an installed or executable agent skill.

The intended application is embedded software, especially C and C++, but the architectural principles apply more broadly.

## 2. Core definition

**Ports and Adapters**, also called **hexagonal architecture**, separates application behavior from the technologies that invoke it or provide external capabilities.

- **Application core:** Implements application policy, use cases, domain rules, algorithms, and state transitions.
- **Port:** An application-facing contract defining an interaction across the application's boundary.
- **Adapter:** Translates between a port and a particular external mechanism or representation.
- **Composition root:** Selects, constructs, and connects the concrete implementations, normally in startup code.

The defining property is dependency direction: external adapters depend on application contracts; application policy does not depend on concrete external adapters.

Runtime calls may flow outward from the core to a peripheral. That does not mean source-code dependencies should point outward. The core calls an application-facing contract, while the peripheral adapter implements that contract.

The hexagon is a drawing convention, not a requirement for six ports, six layers, or six components.

## 3. Relationship to DDD and neighboring patterns

Ports and Adapters is the same architectural pattern in embedded software and in Domain-Driven Design (DDD) applications. DDD is complementary, not required. An embedded core may contain a state machine or control algorithm without aggregates, repositories, or other DDD constructs.

Related techniques are not synonyms:

| Technique | Relationship |
| --- | --- |
| Dependency injection | Connects the core to selected implementations; one implementation technique for the pattern. |
| Hardware abstraction layer (HAL) | Abstracts devices or peripherals; may underlie an adapter or occasionally provide a suitable port directly. |
| Driver | Operates a device; may be used by an adapter or serve as one when its contract fits the application. |
| Layered architecture | Organizes responsibilities into layers; does not by itself establish application-owned boundaries. |
| Clean or Onion Architecture | Related approaches emphasizing inward dependencies; not required terminology or structure. |

A peripheral abstraction is not automatically a useful application port. Prefer contracts expressing application needs over contracts exposing vendor registers, handles, or peripheral configuration.

## 4. Driving and driven ports

**Driving ports**, also called inbound or primary ports, expose application behavior to callers. Examples include processing a command, handling a completed sample, or executing one control step. Driving adapters may include a command parser, task loop, interrupt bridge, or test harness.

**Driven ports**, also called outbound or secondary ports, describe external capabilities the core needs. Examples include obtaining a measurement, commanding an actuator, reading time, or storing configuration. Driven adapters may include sensor drivers, GPIO wrappers, clock implementations, storage implementations, and test fakes.

Inbound/outbound describe the initiator of an interaction, not the physical direction of data. A sensor-reading interface can be a driven port even though measurements enter the application.

An interrupt handler is not automatically a driving adapter. Its architectural role depends on whether it invokes an application interaction or only performs low-level device servicing.

## 5. Boundary and contract design

Start with behavior, not interfaces:

1. Identify application decisions and invariants.
2. Identify external actors and capabilities.
3. Locate boundaries where technology should be replaceable or independently testable.
4. Define the smallest contracts that express the required interactions.
5. Implement adapters and wire them outside the core.

For each port, define the applicable parts of this contract checklist:

- Inputs, outputs, units, ranges, and invalid-value handling.
- Meaning of success, failure, partial completion, and unavailable data.
- Blocking behavior, execution context, and concurrency restrictions.
- Timing guarantees, deadlines, sample age, and timeout behavior.
- Ownership, object lifetime, buffer lifetime, and allocation constraints.
- Initialization, shutdown, and permitted call order.
- Side effects, retry behavior, and repeated-call semantics.

Contracts must preserve relevant physical semantics. Do not hide actuator saturation, stale measurements, calibration status, or device faults when they affect application decisions.

Do not invent timing bounds, hardware capabilities, safety requirements, or vendor API identifiers. Obtain them from project evidence or mark them as unresolved.

## 6. Embedded reference example

Consider a thermostat using fixed-point temperature values in tenths of a degree Celsius.

**Core responsibilities:** Maintain hysteresis state, evaluate temperature against configured thresholds, and select the requested heater state. For this example only, assume the application's specified response to a sensor fault is to request heater off.

**Driving port:** Execute one control step.

**Driving adapters:** A periodic task in production and a test harness on the host.

**Driven ports:** Obtain a temperature measurement and request a heater state.

**Production adapters:** Convert device measurements into the agreed temperature representation and translate heater requests into the selected output mechanism.

**Test adapters:** Supply scripted measurements or faults and record heater requests.

**Composition root:** Initializes the devices and adapters, creates the thermostat, and connects the chosen implementations before starting execution.

Given lower and upper thresholds:

- At or below the lower threshold, request heat on.
- At or above the upper threshold, request heat off.
- Between thresholds, preserve the previous requested state.
- On a sensor fault, request heat off under this example's explicit assumption.

Specify startup state, configuration validation, and recovery behavior. Use arithmetic wide enough for intermediate threshold calculations and check representable ranges.

An off request does not prove the physical heater is off. Feedback, independent interlocks, watchdogs, or other measures may be needed according to actual hazards and requirements. Ports and Adapters is not itself a functional-safety solution.

## 7. C and C++ implementation guidance

### C

Ports can use function-pointer tables with context pointers, or stable functions selected at link time. The context carries instance-specific state without forcing global variables.

- Keep application headers independent of vendor and RTOS headers.
- Document context types, lifetimes, nullability, and initialization requirements.
- Validate required callbacks at a defined boundary.
- Avoid unbounded work and allocation where prohibited.
- Use explicit status results and fixed-width types where the contract requires them.

Link-time substitution can be appropriate when only one implementation is needed per firmware image. Function-pointer tables are useful when multiple instances or runtime selection are required.

### C++

Ports can use abstract interfaces, templates, or other constrained callable contracts.

- References to injected interfaces need not involve heap allocation.
- Virtual dispatch, dynamic allocation, exceptions, and RTTI are separate choices; the pattern requires none of them.
- Templates can provide static binding, but inlining and elimination of overhead depend on the implementation and compiler.
- Give polymorphic interfaces appropriate destruction semantics.
- Make ownership and lifetime explicit, especially for stored references and asynchronous operations.

Do not introduce a general dependency-injection framework unless project complexity warrants it. Straightforward startup wiring is often sufficient.

## 8. Real-time, interrupt, and resource constraints

Keep architectural boundaries compatible with execution requirements:

- Do not call a blocking adapter from a context that cannot block.
- Define whether callbacks run in interrupt context, task context, or a serialized application context.
- Specify event ordering, queue capacity, overflow behavior, and backpressure when queues exist.
- Identify shared state and its synchronization strategy.
- Bound execution time, memory use, stack use, and retry behavior where required.
- Make time an explicit dependency when behavior depends on it; distinguish monotonic elapsed time from civil time.
- Specify timestamp rollover and comparison rules when relevant.

An adapter need not introduce a queue, thread, task, or extra copy. Use those mechanisms only when the system requires them. Conversely, moving code behind an interface does not establish thread safety or determinism.

## 9. Verification strategy

Use different tests for different claims:

| Test level | Evidence sought |
| --- | --- |
| Core unit tests | Rules, state transitions, boundaries, startup, faults, and recovery using deterministic fakes. |
| Port contract tests | Implementations satisfy shared semantics, including status and timing behavior where testable. |
| Adapter integration tests | Correct translation to actual drivers, devices, OS facilities, or protocols. |
| Target/system tests | Scheduling, interrupts, resource limits, physical behavior, and end-to-end timing. |

For the thermostat, test both threshold equalities, the hold band after both on and off states, sensor failure while heating, recovery, startup, and invalid configuration. Add stale-sample and time-related tests if the contracts support those conditions.

Host tests do not prove target timing or electrical correctness. Fakes must model the documented contract, not merely return convenient values. Do not require identical internal call sequences unless those sequences are part of the contract.

## 10. Decision rules and common mistakes

Use the pattern when isolating policy materially improves testability, hardware substitution, product variants, or separation of responsibilities.

Keep it lightweight when software is very small, tightly coupled to a unique mechanism, or governed by constraints that make additional boundaries unhelpful. Abstract selectively; do not wrap every register access or function.

Avoid:

- Vendor types and RTOS handles leaking into otherwise independent application contracts.
- A separate port for every driver method without an application-level rationale.
- Hidden globals or singletons that bypass injected dependencies.
- Core code selecting or constructing concrete hardware adapters.
- Generic interfaces that erase meaningful timing, units, faults, or physical limits.
- Business rules duplicated across hardware and fake adapters.
- Claims of zero overhead, portability, safety, or test coverage without evidence.
- Treating compile success or host tests as proof of correct target behavior.

## 11. Guidance for the skill-building agent

Translate this reference into a reusable skill that can analyze a design, propose boundaries, implement focused changes, and verify the result.

The skill should direct the implementing agent to:

1. Inspect available requirements, source, build settings, and tests before proposing identifiers or structure.
2. Identify the core policy, current dependencies, execution contexts, and resource constraints.
3. Separate confirmed facts, explicit assumptions, and unresolved questions.
4. Describe each proposed port's purpose, initiator, contract, and concrete adapters.
5. Choose the simplest binding mechanism meeting the project requirements.
6. Make incremental changes that preserve specified behavior.
7. Keep composition outside the core and preserve required startup ordering.
8. Test core behavior independently and identify adapter and target verification still needed.
9. Report what was changed, what was actually checked, and remaining risks or unknowns.

Ask targeted questions when missing information affects correctness or safety. Do not silently choose a safe state, scheduler model, hardware interface, or fault-recovery policy. For illustrative examples, label assumptions explicitly.

The resulting skill should include applicability criteria, required inputs, workflow, contract checklist, implementation choices, verification steps, and completion criteria. It should remain adaptable rather than enforce one folder layout, naming convention, framework, or interface mechanism.

## 12. Acceptance checklist

- [ ] Application policy is identifiable and independent of concrete external technology.
- [ ] Driving and driven interactions are correctly classified.
- [ ] Port contracts cover relevant behavior, timing, faults, ownership, and context.
- [ ] Adapters translate mechanisms without duplicating application policy.
- [ ] Composition and initialization are explicit.
- [ ] Binding choices fit the language, toolchain, and resource constraints.
- [ ] Core tests cover required boundaries, states, and failure paths.
- [ ] Adapter integration and target verification obligations are identified.
- [ ] Hardware-specific and safety-related assumptions are visible.
- [ ] Completion claims distinguish proposed, implemented, compiled, tested, and target-verified work.
