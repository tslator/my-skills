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
2. **Pick the transport** with the decision table below. Default to SSE for
   server-only, at-least-current-state updates. Choose WebSocket for sustained
   bidirectional traffic when the browser's send cadence and protocol needs justify
   upgrade complexity. Keep request/response or polling for infrequent or
   low-stakes refreshes.
3. **Wire the extension** (below) on the element that receives updates; the server pushes HTML fragments, so swap semantics stay identical to a normal htmx response.
4. **Define resilience**: rely on the extension's automatic reconnect, add a server heartbeat to detect dead connections, and cap backoff. Record the chosen intervals in the README.
5. **Choose degradation explicitly.** A fallback to polling is required only when the
   service must remain usable behind environments that block the selected push
   transport. Otherwise report the unsupported environment and fail visibly. When a
   fallback is required, choose an interval from freshness, load, and server cost;
   poll a visible region rather than by default.
6. **Verify the selected contract**: for push, kill/restart the server and confirm
   the documented reconnect or resync behavior; for polling, verify interval,
   visibility, and staleness; watch only the heartbeats that this deployment uses.

## SSE vs WebSocket selection
| Criterion | SSE | WebSocket |
|---|---|---|
| Direction | server → client only | bidirectional |
| Protocol | plain HTTP/1.1 or HTTP/2, text only | separate `ws://`/`wss://` upgrade, binary or text |
| Reconnect | browser `EventSource` reconnects and may send `Last-Event-ID` when it resumes | manual: implement backoff and state resync |
| Infra friction | passes through proxies/CDNs like normal HTTP | needs upgrade support; sticky sessions or a fan-out layer |
| Connection limit (HTTP/1.1) | 6 per origin — budget them | 1 carries many topics |
| Use for | notifications, live lists, progress, dashboards | games and sustained bidirectional chat/cursors/controls |

Default: server-only updates that need freshness → SSE; low-frequency or
low-stakes updates may use polling; sustained client-to-server traffic plus push →
WebSocket. Chat that submits occasional messages can remain HTTP forms/htmx plus
SSE; collaboration does not imply WebSocket until its actual send frequency and
latency target do. If push cannot meet the requirements, use request/response or
state resync and document the unsupported guarantee.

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
- SSE: `EventSource` reconnects automatically with a server-controlled delay
  (`retry: 3000`). If the product requires resumable events, assign durable event
  IDs and retain enough server history to replay after `Last-Event-ID`; then test
  the replay window. IDs alone do not provide storage, ordering, exactly-once
  delivery, or lossless recovery. If retention is not provided, resync the current
  state after reconnect and state that missed events are not replayed.
- WebSocket: reconnect with exponential backoff (1 s → 2 s → 4 s … capped at 30 s, plus jitter) and resynchronize state with a normal htmx GET after reconnect — never assume missed messages are replayed.
- Heartbeat: use a server comment line (SSE) or transport ping when the deployment's
  idle-proxy timeout or stale-state requirements need it; choose cadence and missed
  beat threshold from that timeout. A long-lived stream without heartbeat
  verification can look alive while stale, so either prove the proxy/transport
  behavior or add the heartbeat and recovery path.
- Show staleness honestly: attach `hx-indicator`-style state to the live region so a dropped connection is visible, not a frozen panel.

## Polling as fallback
- Use `hx-trigger="every:30s"` as an initial example, not a universal interval, when
  push is blocked or the update is low-stakes (counts, "posted N min ago"). Derive
  the interval from acceptable staleness and server load; record the reason.
- Poll only visible regions: pause with `hx-trigger="every:30s, from:visible"` semantics or stop polling when the tab is hidden.
- Polling is the degradation target, not the design: if you write `every:`, note in a comment why SSE/WebSocket was rejected.

## Rules
- Prefer SSE for server-only updates, but allow request/response or polling when
  there is no freshness need that justifies a persistent connection.
- A live-connection design states its heartbeat/reconnect contract and, after
  disconnect, either replays retained events or resynchronizes current state.
- Reconnect backoff is capped and jittered; choose the cap from recovery latency
  and server load rather than assuming 30 seconds for every application.
- Polling intervals derive from freshness/load requirements, are scoped to visible
  content when possible, and record why polling was selected.
- Pushed payloads are HTML fragments from the same partials as page load (see web-templating); never JSON rendered client-side.

## Done when
- Transport choice matches the decision table and is recorded in the README with heartbeat/reconnect intervals.
- Kill-and-restart verification passes for the chosen guarantee: resumable events
  replay within the stated window, or the current state is resynchronized.
- Heartbeats, if required, are observed on the wire and dead connections surface
  as stale; deployments without heartbeats record why idle detection is sufficient.
- Polling (where used) matches the documented interval/load policy and is visibility-scoped when applicable.
