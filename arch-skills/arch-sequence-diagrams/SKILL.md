---
name: arch-sequence-diagrams
description: Use when showing ordered message exchange between lifelines. Covers calls, replies, activation, asynchronous messages, alternatives, loops, and failure paths. Not for Mermaid or PlantUML sequence syntax (see arch-mermaid-design-diagrams, arch-plantuml), wire-level protocol handshakes (see arch-protocol-views).
---

# Create Sequence Diagrams

## Scope
In: an interaction (request flow, protocol exchange at application level,
incident replay) whose participants and message order must be shown.
Out (see other skills): tool syntax → `arch-mermaid-design-diagrams`,
`arch-plantuml`; wire-level protocol semantics (retransmission, correlation
IDs) → `arch-protocol-views`; state-centric behavior →
`arch-state-machine-diagrams`.

## Workflow
1. **Name the scenario in the title.** "Happy path: checkout with saved card",
   "Failure: payment gateway timeout". One scenario per diagram; two scenarios
   on one timeline is unreadable (see `arch-large-diagrams`).
2. **Declare lifelines in interaction order.** Each lifeline is an element
   from the structural view (container, component, or class) — do not invent
   new names mid-diagram (see `arch-validate-cross-view`). Group internal
   collaborators behind one lifeline unless their split is the point.
3. **Order messages top-down in time.** Solid arrow = synchronous call,
   dashed arrow = reply, `->>`/async arrow = fire-and-forget. Activation bars
   show when a lifeline is busy — mark them when nesting depth would otherwise
   confuse.
4. **Use interaction fragments for branching:**
   - `alt/else` for mutually exclusive paths,
   - `opt` for optional,
   - `loop` for repetition (with bounds when known),
   - `par` for concurrent tracks,
   - `break` for early exit.
   Guard conditions label the fragment, not the message.
5. **Draw failure paths explicitly.** Timeouts, retries, and error replies are
   first-class messages (`alt` with a failure branch); a sequence diagram that
   only shows success hides the incident you are investigating (see
   `arch-resilience-views` for policy-level retry/circuit-breaker views).
6. **Verify**: walk each lifeline top-to-bottom — every activation should have
   a matching return or a stated non-return (async); every `alt` branch must
   terminate somewhere.

## Message conventions

| Arrow | Meaning |
|---|---|
| `A ->> B: call` | synchronous call |
| `B -->> A: result` | return |
| `A -) B: event` | asynchronous / fire-and-forget |
| `B --xA: fault` | error/exception return |
| `note over A` | invariant or assumption worth stating |

## Rules
- Never fabricate message order from memory when logs or code exist; cite the
  trace or code path (see `arch-evidence-model`).
- Never use a sequence diagram for static structure or class relationships
  (see `arch-class-diagrams`).
- Never nest fragments deeper than two levels; deeper logic is a second
  scenario diagram (see `arch-large-diagrams`).
- Never mix abstraction levels on one timeline (browser lifeline calling a
  database directly); lifelines share the level declared in the caption.

## Done when
- Title names exactly one scenario, including failure scenarios when drawn.
- Lifelines match structural-view element names; order matches real time.
- All branches, loops, and failure paths are fragment-typed and guarded.
- Every activation has a matching return or documented async semantics.
