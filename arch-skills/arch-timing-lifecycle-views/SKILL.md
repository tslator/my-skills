---
name: arch-timing-lifecycle-views
description: Use when depicting startup, shutdown, periodic behavior, deadlines, and timing dependencies. Covers separating illustrative timing from measured timing using supported timing or sequence notation. Not for interrupt priority design (see arch-task-interrupt-views), state semantics (see arch-state-machine-diagrams).
---

# Create Timing and Lifecycle Views

## Scope
In: temporal behavior of an embedded or real-time system — startup and
shutdown sequences, periodic task behavior, deadlines, and timing
dependencies between activities.
Out (see other skills): interrupt/task priority structure →
`arch-task-interrupt-views`; state semantics → `arch-state-machine-diagrams`;
generic service latency → `arch-sequence-diagrams`, `arch-resilience-views`.

## Workflow
1. **Pick the view kind by the question:**
   - *startup/shutdown lifecycle*: ordered phases with dependencies (power →
     clock config → peripheral init → self-test → run); a sequence or
     activity-style view with durations where known;
   - *periodic behavior*: task activations over a time axis (Gantt-style or
     timing diagram) showing periods, offsets, and jitter;
   - *deadline view*: per activity, worst-case execution time vs its
     deadline, and the slack between them.
2. **Label every timing value with its provenance class — the skill's core
   rule:**
   - `measured` (logic analyzer, trace, benchmark — cite the run),
   - `WCET analysis` (tool + version),
   - `spec` (datasheet figure),
   - `illustrative` (drawn to explain, not to prove).
   Illustrative timing without the label is how a sketch becomes a false
   guarantee in review (see `arch-evidence-model`).
3. **Draw timing dependencies as constraints between bars/events**: "ADC
   sample must reach CAN TX within 5 ms", "self-test ≤ 200 ms or watchdog
   bites". State the constraint on the diagram; whether it holds is a claim
   with a provenance class (see `arch-task-interrupt-views` for the contexts
   that carry the timing).
4. **Show watchdog and supervision timing** where they exist: window
   watchdogs, heartbeat periods, and which phase must service them —
   startup-timeout interactions are a classic field failure (see
   `arch-availability-recovery-views` for server-side equivalents).
5. **Use supported notation**: sequence diagrams with duration markers,
   Gantt syntax where the tool offers it (Mermaid `gantt`, PlantUML timing),
   or a hand-drawn time axis with a scale (see `arch-mermaid-design-diagrams`,
   `arch-plantuml` for mechanics). Always draw a time scale; an unscaled
   timing diagram is decoration.
6. **Verify**: every number carries a provenance label; every constraint has
   a stated pass/fail status or `unverified`; re-check the arithmetic —
   period ≥ WCET is the minimum sanity pass (see
   `arch-validate-implementation-evidence`).

## Provenance legend template

| Marker | Meaning |
|---|---|
| `12 ms (measured, trace 2026-11)` | empirical, citable |
| `WCET 8 ms (aiwcet 0.15)` | analysis tool result |
| `tSU 50 µs (DS §6.2)` | datasheet figure |
| `~illustrative` | explanatory only, no claim |
| `⚠ slack < 0` | deadline violated in the shown numbers |

## Rules
- Never present illustrative timing without the marker; unlabeled numbers
  read as measured (see `arch-acceptance-criteria`).
- Never mix measured and datasheet figures in one sum without saying so.
- Never draw a deadline view without a time scale and units on every value.
- Never imply schedulability is proven; the view documents the budget, the
  analysis proves it (see `arch-task-interrupt-views` for context model).

## Done when
- The view kind (lifecycle / periodic / deadline) matches the question.
- Every timing value carries a provenance class.
- Constraints between activities are drawn with pass/fail/unverified status.
- Watchdog and supervision timing is included where the design has it.
