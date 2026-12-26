# Plan: worker placement modes for the fleet skills

Both fleet skills spawn bead-workers as sibling panes inside the initiator's
tab (the herdr skill's default topology). Users want alternatives:

1. **Fleet tab** — the initiator's tab stays untouched; all worker panes open
   in one new tab.
2. **Tab per bead** — each worker gets its own new herdr tab, labelled with
   the bead it works on.

Verified against the installed herdr binary (`herdr tab|pane|agent --help`,
`herdr --skill`): both are fully supported, and everything after spawn is
topology-agnostic — `agent prompt/wait/read` target agent *names*, so only the
spawn and cleanup steps change. The herdr skill forbids creating tabs unless
the user explicitly requests that topology; asking the user for a placement
choice satisfies this.

Locked decisions:

- **`sibling` (today's behavior) remains the default** in both skills. The
  placement question is asked once (per batch for the orchestrator, per
  session for the pilot) and skipped when the user already stated a
  preference at invocation.
- **The pilot gets two modes only** (`sibling`, `tab-per-bead`): with exactly
  one worker in flight, a "fleet tab" is indistinguishable from a
  one-worker "tab per bead".
- **Placement details live in a per-skill `references/placement.md`**;
  SKILL.md gains only the choice point and cleanup hooks (the pilot is at its
  120-line ceiling).
- **Status labels** (tab-per-bead only): rename the worker's tab at bead end
  (`✅ <id>` / `⛔ <id>`) so the tab bar doubles as a status board.

## Placement modes

| Mode | Topology | Spawn flow | Cleanup |
|---|---|---|---|
| `sibling` (default) | worker panes in the initiator's tab | `herdr pane split --current --direction right --cwd "$PWD" --no-focus` (current behavior) | close worker agent + its pane |
| `batch-tab` (orchestrator only) | one new tab per batch; one pane per worker | `herdr tab create --label "fleet: <batch>" --cwd "$PWD" --no-focus` → first worker in `.result.root_pane`; each further worker via `herdr pane split <fleet-pane> --direction right|down --cwd "$PWD" --no-focus`, alternating directions per the herdr layout rules | close each worker agent + pane, then the fleet tab |
| `tab-per-bead` | one new named tab per worker | `herdr tab create --label "<bead-id> <2–3-word title>" --cwd "$PWD" --no-focus` → `agent start <name> --kind <kind> --pane <root-pane>` | close worker agent + its tab; rename tab at bead end |

Invariants shared by all modes (stated once in each placement reference):

- Always `--no-focus` and `--cwd "$PWD"`; parse IDs from JSON
  (`tab create` → `.result.tab` / `.result.root_pane`; `pane split` →
  `.result.pane.pane_id`). Never derive IDs from tab order.
- A new tab's root pane is a fresh shell; `agent start --timeout` waits for
  interactive readiness. On `agent_not_ready`, wait for `idle` before
  prompting — never race the shell.
- The warm-up → Build-switch → verify watermark procedure is identical in
  every mode.
- Agent naming: `worker-<n>` for `sibling`/`batch-tab`; `worker-<bead-id>`
  for `tab-per-bead` (agent names are server-scoped and must be unique — the
  bead ID guarantees it).
- Close only tabs, panes, and agents you created; the user's layout is
  untouched.

## File changes

### 1. New `fleet-skills/fleet-orchestrator/references/placement.md` (~55 lines)

Mode table above, exact command flows with JSON paths, readiness handling,
naming rules, per-mode cleanup, tab-status-label recipe
(`herdr tab rename <TAB_ID> "✅ <id>"`), and the "ask once per batch, default
sibling, skip if stated at invocation" rule.

### 2. `fleet-skills/fleet-orchestrator/SKILL.md` (orchestrator — length-exempt)

- Step 2 "Spawn workers": prepend the placement choice (one `question`
  tool call: `sibling` / `batch-tab` / `tab-per-bead`, default `sibling`,
  skipped when the user stated it) and point to
  `references/placement.md` for the per-mode spawn flows. Keep the existing
  warm-up/Build-switch paragraph unchanged.
- Step 6 "Wind down": add per-mode cleanup — close worker panes first, then
  the fleet tab (`batch-tab`) or the worker tabs (`tab-per-bead`); report any
  tab left running.
- Rules: extend the focus rule to note tabs are created only after the user
  chose a tab mode; "do not close … tabs … you did not create" already covers
  tab closure.
- "Done when": every spawned tab is closed or reported as intentionally left
  running.

### 3. New `fleet-skills/fleet-bead-pilot/references/placement.md` (~45 lines)

The two pilot modes (`sibling`, `tab-per-bead`) with the same invariants, the
tab-label status recipe, and the "ask once per session, default sibling, skip
if stated at invocation" rule. Note that the one-worker invariant and the
`bead-worker` name are unchanged by placement; `tab-per-bead` additionally
labels the tab with the bead ID.

### 4. `fleet-skills/fleet-bead-pilot/SKILL.md` (net-zero lines; hard 120 cap)

- Step 2 "Dispatch & monitor worker": one sentence — ask placement once per
  session (default `sibling`), follow `references/placement.md` for the
  spawn; record the tab ID when a tab mode is chosen.
- Step 4 item 3: close the worker's tab in `tab-per-bead` mode; rename it
  with the outcome label before closing (or when leaving it running).
- Rules: one line — create tabs only in a user-chosen tab mode; close only
  tabs you created.
- Offset the additions by compressing the verbose warm-up paragraph in step 2
  (the watermark procedure is duplicated in the placement reference anyway).

### 5. `fleet-skills/taxonomy.csv`

- Orchestrator row: mention worker placement modes in the brief description.
- Pilot row: unchanged (placement is an internal option, not a selection
  trigger).

## Bead breakdown

1. `fleet-orchestrator`: placement reference + SKILL.md hooks (steps 2, 6,
   Rules, Done when).
2. `fleet-bead-pilot`: placement reference + SKILL.md hooks with net-zero
   line budget (steps 2, 4, Rules).
3. Taxonomy row update + full validation pass (below).

Bead 3 depends on 1 and 2.

## Validation

- `python3 scripts/check_skills.py` passes.
- `wc -l` on `fleet-bead-pilot/SKILL.md` ≤ 120; orchestrator stays
  proportionate despite exemption.
- Cross-check every command in the placement references against
  `herdr --skill` output (tool-owned authority; nothing vendored).
- Manual dry-run in a herdr session, one batch per mode: focus stays with the
  initiator (`--no-focus`), tab labels render, `agent prompt/wait/read` work
  by name in all modes, and every exit path closes exactly the
  tabs/panes/agents created.
