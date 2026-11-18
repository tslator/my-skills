---
name: web-realtime-updates
description: Use when pushing live updates to the browser. Covers SSE-vs-WebSocket selection, htmx sse and ws extensions, reconnect and heartbeat handling, polling as fallback. Not for htmx request mechanics (see web-htmx), server-side transport implementation (out of scope for v1).
---

# Realtime Browser Updates

## Scope
In: transport selection (SSE vs WebSocket vs polling), htmx `sse`/`ws` extension usage, reconnect and heartbeat client behavior, polling fallback policy.
Out (see other skills): hx attributes, swaps, and response conventions → web-htmx; fragment rendering → web-templating; interactivity tier decisions → web-frontend-practices; browser test flows → web-frontend-testing; server-side transport implementation (broker, fan-out, scaling) → out of scope for v1.

## Workflow
1. **Confirm the need for push.** Live updates are justified when data changes without user action (auctions, notifications, collaborative state). If updates only follow user actions, a plain htmx request round-trip is enough — see web-htmx.
2. **Pick the transport** with the decision table below; default to SSE. Choose WebSocket only when the browser must *send* continuously, not just receive.
3. **Wire the extension** (below) on the element that receives updates; the server pushes HTML fragments, so swap semantics stay identical to a normal htmx response.
4. **Define resilience**: rely on the extension's automatic reconnect, add a server heartbeat to detect dead connections, and cap backoff. Record the chosen intervals in the README.
5. **Keep a polling fallback** where SSE/WebSocket may be blocked (locked-down proxies, old enterprise proxies) — degrade to `hx-trigger="every:Ns"` with N ≥ 10.
6. **Verify**: open the page, kill the server, restart it, and confirm the client reconnects and the region updates without a manual reload; watch the Network tab for heartbeat cadence.

## SSE vs WebSocket selection
| Criterion | SSE | WebSocket |
|---|---|---|
| Direction | server → client only | bidirectional |
| Protocol | plain HTTP/1.1 or HTTP/2, text only | separate `ws://`/`wss://` upgrade, binary or text |
| Reconnect | built into the browser `EventSource` (auto, with `Last-Event-ID` resume) | manual: implement backoff + state resync |
| Infra friction | passes through proxies/CDNs like normal HTTP | needs upgrade support; sticky sessions or a fan-out layer |
| Connection limit (HTTP/1.1) | 6 per origin — budget them | 1 carries many topics |
| Use for | notifications, live lists, progress, dashboards | chat, collaboration cursors, games, frequent client sends |

Decision rule: server-only updates → SSE; continuous client sends → WebSocket; anything else → no push at all (request round-trip or polling).

## htmx extensions
```html
<!-- SSE: server pushes rendered fragments on topic "messages" -->
<div hx-ext="sse" sse-connect="/events/room-42" sse-swap="message" hx-swap="beforeend"></div>

<!-- WebSocket: connect once, send with any hx request inside the socket -->
<div hx-ext="ws" ws-connect="/ws/room-42">
  <form ws-send>...</form>
</div>
```
- `sse-swap` takes one topic or a comma list; `sse-swap="*"` accepts all event names.
- The server sends each message as an HTML fragment; out-of-band swaps and swap strategies work exactly as in web-htmx.
- `ws-send` marks which requests travel over the socket instead of HTTP; responses arrive as ordinary swap messages.
- Auth: cookies ride automatically on same-origin SSE; for token auth use the `sse` extension's connect URL with a short-lived token in the query string — never a long-lived secret in a URL (see web-frontend-security).

## Reconnect and heartbeat
- SSE: `EventSource` reconnects automatically with a server-controlled delay (`retry: 3000`); emit `id:` on every event so the browser resumes with `Last-Event-ID` and no messages are lost.
- WebSocket: reconnect with exponential backoff (1 s → 2 s → 4 s … capped at 30 s, plus jitter) and resynchronize state with a normal htmx GET after reconnect — never assume missed messages are replayed.
- Heartbeat: server comment line `: ping\n\n` (SSE) or a ping frame every 15–30 s; client treats two missed heartbeats as a dead connection and forces reconnect. Without heartbeats, idle proxies silently drop streams.
- Show staleness honestly: attach `hx-indicator`-style state to the live region so a dropped connection is visible, not a frozen panel.

## Polling as fallback
- Use `hx-trigger="every:30s"` (minimum 10 s, justified in a comment) when push is blocked or the update is low-stakes (counts, "posted N min ago").
- Poll only visible regions: pause with `hx-trigger="every:30s, from:visible"` semantics or stop polling when the tab is hidden.
- Polling is the degradation target, not the design: if you write `every:`, note in a comment why SSE/WebSocket was rejected.

## Rules
- Never open a WebSocket for server-only updates; use SSE.
- Every live connection has a heartbeat and a reconnect path that resyncs state via a normal GET.
- Reconnect backoff is capped (≤ 30 s) and jittered; no tight reconnect loops.
- Polling intervals are ≥ 10 s, scoped to visible content, and carry a comment justifying the absence of push.
- Pushed payloads are HTML fragments from the same partials as page load (see web-templating); never JSON rendered client-side.

## Done when
- Transport choice matches the decision table and is recorded in the README with heartbeat/reconnect intervals.
- Kill-and-restart test passes: the region reconnects and updates without a manual reload.
- Heartbeat observed on the wire; dead connections surface as visible stale state, not silence.
- Polling fallback (where used) is ≥ 10 s, visibility-scoped, and justified in a comment.
