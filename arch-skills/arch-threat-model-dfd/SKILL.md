---
name: arch-threat-model-dfd
description: Use when annotating a data-flow diagram for structured threat analysis. Covers trust boundaries, entry points, and attack-surface annotation of processes, stores, and external entities. Not for base DFD notation (see arch-data-flow-diagrams), network segmentation (see arch-network-trust-zones).
---

# Create Threat-Model Data-Flow Views

## Scope
In: an existing DFD (see `arch-data-flow-diagrams`) to annotate for threat
analysis: trust boundaries, entry points, and attack-surface marks on
processes, stores, and external entities.
Out (see other skills): base DFD construction and balance →
`arch-data-flow-diagrams`; network segment/firewall layout →
`arch-network-trust-zones`; identity/token flows → `arch-identity-flows`;
data classification marks → `arch-sensitive-data-overlays`.

## Workflow
1. **Start from a balanced DFD.** If none exists, build it first with
   `arch-data-flow-diagrams` — threat modeling an unbalanced diagram
   inherits its missing flows as blind spots.
2. **Draw trust boundaries as crossing lines** wherever trust changes:
   client↔server, internet↔VPC, service↔service across ownership lines,
   process↔store. Every flow crossing a boundary is an attack surface;
   crossings are the analysis targets (see `arch-evidence-model` for where
   boundaries actually exist).
3. **Enumerate entry points on each boundary**: listeners, file uploads,
   message consumers, admin consoles, physical ports. Label each with
   exposure (`internet-facing`, `partner-only`, `internal`) — exposure drives
   threat priority.
4. **Annotate elements with threat-relevant properties:**
   - processes: privilege level, input validation status, `untrusted input`
     marks;
   - stores: data sensitivity class, whether data crosses a boundary
     unencrypted (see `arch-sensitive-data-overlays` for classification
     vocabulary);
   - external entities: trust level and who controls them.
5. **Apply a threat checklist per crossing (STRIDE-style)** and record
   findings as numbered callouts on the diagram: `T1 spoofing: no auth on
   consumer`, `T2 tampering: unsigned webhook`. The diagram points to
   findings; the enumeration lives in the notes table beside it.
6. **Verify**: every flow crossing a trust boundary has been considered —
   an unreviewed crossing is marked `not yet analyzed`, not left silently
   clean (see `arch-review-assumptions`).

## Annotation legend

| Mark | Meaning |
|---|---|
| dashed wavy line | trust boundary crossing |
| `⚡` on entry point | internet-facing entry |
| `T<n>` callout | logged threat finding (table beside view) |
| `unvalidated input` | process accepts unchecked data |
| `not yet analyzed` | boundary crossing pending review |

## Rules
- Never annotate threats on an informal sketch; the base must be a proper
  DFD with named flows (see `arch-data-flow-diagrams`) — vague flow names
  hide what is actually crossing.
- Never mark a boundary "secure" without the control that secures it; the
  control gets drawn or cited (see `arch-sensitive-data-overlays`).
- Never include real credentials, keys, or exact exploit steps in the
  artifact; findings describe class and control, not recipes.
- Never reuse a stale threat model after architecture changes; re-run on
  material change (see `arch-current-future-state`).

## Done when
- Every trust boundary crossing is drawn and its flows enumerated.
- Every entry point has an exposure label.
- Each crossing has either a STRIDE-style finding callout or an explicit
  "analyzed, no finding" / "not yet analyzed" mark.
- The findings table beside the view lists each `T<n>` with its control
  status.
