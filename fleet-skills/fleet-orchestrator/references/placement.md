# Worker placement modes

Choose placement **once per batch** with the `question` tool — options
`sibling` (default), `batch-tab`, `tab-per-bead`. Skip the question when the
user already stated a preference at invocation (e.g. "one tab per bead").
`sibling` keeps the initiator's tab layout exactly as before.

| Mode | Topology | Agent names |
|---|---|---|
| `sibling` (default) | worker panes in the initiator's tab | `worker-<n>` |
| `batch-tab` | one new tab for the batch; one pane per worker | `worker-<n>` |
| `tab-per-bead` | one new named tab per worker | `worker-<bead-id>` |

Agent names are server-scoped and must be unique; the bead ID in
`worker-<bead-id>` guarantees it.

## Spawn flows

Always `--no-focus` and `--cwd "$PWD"`; parse every ID from the JSON
response — never from tab or pane order.

**sibling** (current behavior):

```bash
herdr pane split --current --direction right --cwd "$PWD" --no-focus   # .result.pane.pane_id
```

**batch-tab** — create the batch tab once, then split inside it:

```bash
herdr tab create --label "fleet: <batch>" --cwd "$PWD" --no-focus     # .result.tab, .result.root_pane
herdr pane split <root-pane> --direction right --cwd "$PWD" --no-focus
```

The first worker occupies the tab's root pane; each further worker splits an
existing fleet pane. Alternate `right` and `down` per the herdr layout rules
so the grid stays readable.

**tab-per-bead** — one tab per issue, labelled with the bead:

```bash
herdr tab create --label "<bead-id> <2–3-word title>" --cwd "$PWD" --no-focus
```

Start each worker in the tab's `.result.root_pane`:

```bash
herdr agent start worker-<bead-id> --kind <kind> --pane <root-pane>
```

A new tab's root pane is a fresh shell; `agent start --timeout` waits for
interactive readiness. On `agent_not_ready`, wait for `idle` before
prompting — never race the shell. The warm-up → Build-switch → verify
watermark procedure from the workflow is identical in every mode.

## Cleanup and status labels

Close only tabs, panes, and agents you created; leave the user's layout
untouched. Per worker: close the agent, then its pane. Then per mode:

- `sibling`: nothing further.
- `batch-tab`: after all worker panes are closed, `herdr tab close <batch-tab-id>`.
- `tab-per-bead`: `herdr tab close <tab-id>` per finished bead. Before
  closing (or when leaving a tab running), label the outcome so the tab bar
  is a status board:

```bash
herdr tab rename <tab-id> "✅ <bead-id>"   # or "⛔ <bead-id>" when blocked
```
