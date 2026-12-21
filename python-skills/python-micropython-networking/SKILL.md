---
name: python-micropython-networking
description: Use when implementing MicroPython network, socket, stream, or TLS behavior. Covers build-specific module availability, link association, IP, DNS, TCP, timeouts, partial reads, stream termination, and authenticated TLS requirements. Not for device deployment (see python-micropython-device-workflow), host-side broker patterns (see python-messaging-and-events), or target verification strategy (see python-micropython-testing).
---

# MicroPython Networking

## Scope
In: firmware-specific `network`, `socket` and `ssl` usage; link, addressing,
name resolution, connection, timeout, stream and TLS verification behavior.
Out (see other skills): device flashing and network-startup lifecycle →
python-micropython-device-workflow; broker architecture and MQTT semantics →
python-messaging-and-events; host/device test evidence →
python-micropython-testing.

## Workflow
1. **Identify the target network stack**: record port, board, firmware release or
   custom build, network interface, transport and trust requirements. Confirm
   whether `network`, `socket`, `ssl`, `getaddrinfo`, polling/select and the
   exact method arguments actually exist in this build.
2. **Verify stages separately**: association or link, IP acquisition, DNS, TCP
   connection, protocol/TLS negotiation, and application exchange are distinct.
   A pass at an earlier stage is not proof of the next.
3. **Define blocking and timeout contracts**: determine how the target behaves
   for connect, DNS, read, write and TLS handshake. Set or verify applicable
   timeouts; do not infer timeout units, defaults or nonblocking behavior from
   CPython.
4. **Implement stream consumption defensively**: loop until the protocol's
   required length, boundary or termination is reached. Distinguish an
   exception, empty result, `None`, short count and end of stream according to
   the target API.
5. **Define TLS authentication explicitly**: for authenticated TLS, verify the
   required certificate mode, trust store, hostname handling and clock. Report
   unauthenticated or incomplete verification as such; a handshake alone is
   not evidence that the peer was authenticated.
6. **Test one failure at a time**: no link, no IP, DNS failure, refusal,
   stalled read, partial response, disconnect, invalid certificate and bad
   clock as applicable. Report each check as documented, observed on the
   target, or unverified → python-micropython-testing.

## Build and API compatibility
- MicroPython network APIs are port- and build-dependent. A familiar module
  name does not prove an interface, constructor, option or method exists.
- Use the documentation for the installed release and verify the exact import,
  arguments and return values on target when availability is uncertain.
- A CPython package or native extension does not become device-compatible
  because it installs on the host. Require an explicitly supported
  MicroPython client and dependency set.
- Network startup can be device-specific and may persist across soft reset.
  Keep firmware, interface and lifecycle details with
  python-micropython-device-workflow.

## Timeouts and streams
- DNS, connection, read, write and TLS handshake can each block differently.
  Verify every applicable timeout path rather than relying on one global idea
  of a socket timeout.
- A read requesting N bytes may return fewer than N bytes. Use explicit length,
  framing or delimiter rules rather than assuming one read is one message.
- The exact meaning of empty bytes, `None`, an exception and a short count is
  API-specific. Do not normalize them into the same condition unless the
  protocol intentionally accepts those outcomes.
- A stream write result does not necessarily prove the peer received or
  processed the full application message. Track required flush, framing,
  acknowledgement and reconnect semantics separately.
- For reused buffers, parse only the returned byte count; a stale suffix from
  an earlier transaction is not part of the new message.

## TLS and authenticated identity
- Before coding TLS, verify what certificate validation mode the port and
  firmware expose. Do not present a mode that disables verification as
  authenticated TLS.
- Verify how trust anchors or certificates are loaded, their memory impact,
  format and lifecycle. A hostname string passed to a client is not proof that
  the implementation validates it.
- Verify the required clock behavior: authenticated certificate checks may
  require a valid date/time. A clock that has not been set can fail validation
  or invalidate the result.
- A successful handshake proves only the checks actually performed by that
  client/configuration. Record certificate, hostname and clock checks before
  calling the peer authenticated.
- Avoid hiding TLS failures behind a retry that changes to a less secure mode.
  Preserve the original operation and target-specific error for diagnosis.

## Rules
- Never infer CPython socket, `select`, SSL, timeout or return-value behavior.
- Never report "connected" from link association, DHCP, DNS or a socket
  handshake alone; name the stage actually observed.
- Never treat a short read as a complete message or as equivalent to EOF,
  `None`, and an exception without the API's contract.
- Never describe a TLS peer as authenticated without verified certificate,
  trust, hostname, and clock requirements appropriate to the target.
- Never retry into disabled verification, and never hide the network operation
  that failed.
- Never assume the device or current firmware supports a library merely
  because a host environment installed it.

## Done when
- The target port/build, interface and exact network modules/options are
  documented or unavailable assumptions are marked unverified.
- Link, addressing, DNS, TCP, protocol/TLS and stream stages have separate
  checks and failure handling.
- Read/write loops honor the actual result and termination contract without
  parsing stale buffer tails.
- Timeouts and blocking behavior are verified for each relevant operation, or
  the missing target check is explicit.
- Authenticated TLS includes supported trust, certificate, hostname and clock
  behavior; a handshake-only result is not called authenticated.
