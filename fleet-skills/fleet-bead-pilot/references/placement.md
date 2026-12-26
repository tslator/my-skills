# Worker placement modes (single worker)

Choose placement **once per session** with the `question` tool — `sibling`
(default: a pane in the pilot's tab) or `tab-per-bead` (a new tab labelled
with the current bead). Skip the question when the user already stated a
preference at invocation. The one-worker invariant and the agent name
`bead-worker` are unchanged by placement; the same worker is reused across
the Gate 2 revision loop in every mode.

| Mode | Topology |
|---|---|
| `sibling` (default) | worker pane inside the pilot's tab (previous behavior) |
| `tab-per-bead` | one new tab per bead, labelled `"<bead-id> <2–3-word title>"` |

## Spawn flows

Always `--no-focus` and `--cwd "$PWD"`; parse every ID from the JSON
response — never from tab or pane order.

**sibling** (previous behavior):

```bash
herdr pane split --current --direction right --cwd "$PWD" --no-focus   # .result.pane.pane_id
```

**tab-per-bead**:

```bash
herdr tab create --label "<bead-id> <2–3-word title>" --cwd "$PWD" --no-focus   # .result.tab, .result.root_pane
herdr agent start bead-worker --kind <kind> --pane <root-pane>
```

A new tab's root pane is a fresh shell; `agent start --timeout` waits for
interactive readiness. On `agent_not_ready`, wait for `idle` before
prompting — never race the shell. The warm-up → Build-switch → verify
watermark procedure from the workflow is identical in every mode.

## Cleanup and status labels

Close only the tab, pane, and agent you created; leave the user's layout
untouched. When the bead ends (closed, aborted, or worker crashed):

- `sibling`: close `bead-worker`, then its pane.
- `tab-per-bead`: label the tab with the outcome, then close the agent and
  the tab:

```bash
herdr tab rename <tab-id> "✅ <bead-id>"   # or "⛔ <bead-id>" when blocked
herdr tab close <tab-id>
```

Rename first even when the user asks to leave the tab running, so the tab bar
stays a status board.
