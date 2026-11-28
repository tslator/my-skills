---
name: c-constrained-network-protocols
description: Use when talking to constrained IoT networks. Covers CoAP request and observe, MQTT-SN and gateway gateways, UDP reliability and retransmission, payload encoding, sleep-friendly keepalive, security and credential provisioning, interoperability testing with brokers. Not for TCP socket servers (see c-network-programming), Linux socket scaling (see c-event-driven-io), fieldbus physical layers (see c-embedded-fieldbus-serial).
---

# Constrained Network Protocols

## Scope
In: CoAP requests/observe, MQTT-SN and gateways, UDP reliability and retransmission,
payload encoding, sleep-friendly keepalive, DTLS/credential provisioning, broker
interoperability testing.
Out (see other skills): TCP servers and sockets → c-network-programming, Linux event
loops → c-event-driven-io, CAN/Modbus/UART physical layers →
c-embedded-fieldbus-serial, radio duty cycling → c-low-power-design.

## Workflow
1. **Pick the protocol by the network topology, not fashion**: CoAP when devices are
   servers or use observe (pull model, request/response over UDP); MQTT-SN when a broker
   fans out to many subscribers (push model, usually behind a gateway). Record the choice
   and the topology diagram in the repo.
2. **Implement the message layer as pure encode/decode first** (CoAP header/options,
   MQTT-SN packets, CBOR payload codec), host-tested byte-for-byte against spec examples →
   c-embedded-testing; the transport (raw UDP, or a serial link to a gateway) is injected.
3. **Get reliability right at the right layer**: CoAP has its own confirm/retransmit
   (ACK, retransmit with backoff, MAX_RETRANSMIT); MQTT-SN has QoS levels and a gateway
   proxy. Never add a second retry loop on top of the protocol's own — retry storms are
   how a recovering fleet kills the network again.
4. **Design the sleep/keepalive contract before coding**: the device's duty cycle must
   match the broker's keepalive and the gateway's reachability window; a sleeping CoAP
   server cannot answer observe notifications without a queued/late mode → plan the
   energy budget with the protocol timers → c-low-power-design.
5. **Provision credentials per device, from the factory**: DTLS PSK per-device keys or
   certificates, never a shared fleet PSK; have a rotation and a factory-provisioning
   step → c-crypto-usage for the primitives, c-secure-coding for the threat model.
6. **Verify interoperability early**: real brokers/servers (e.g., a public CoAP server,
   a standard MQTT(-SN) broker/gateway), not just your own loopback peer; run a
   conformance checklist and a lossy-link soak (netem or a real weak link) →
   c-embedded-testing.

## CoAP on constrained nodes
- Request/response with NON or CON messages; retransmission: initial timeout ~2 s,
  exponential backoff, MAX_RETRANSMIT=4 by default — tune deliberately, document it.
- **Observe (RFC 8641)**: register interest, then notifications carry an ascending
  instance number; clients must detect out-of-order and gaps (the 24-bit wrap rule) —
  a client that trusts order silently applies stale data.
- Block-wise transfer (BLOCK1/BLOCK2) for payloads > ~1 KB; many stacks get the
  boundary conditions wrong — test sizes of exactly block-size ± 1.
- Token (not Message ID) matches responses to requests; reuse tokens per outstanding
  request, never globally, or concurrent requests cross-talk.
- DTLS: handshake costs a battery — reuse sessions (resumption / early data where the
  stack supports it) and align the first TX with the handshake so radio time is one burst
  → c-low-power-design.

## MQTT-SN and gateways
- Roles: node ↔ **gateway** ↔ broker. The gateway proxies registration
  (REGISTER/REGACK), topic aliases (critical: short IDs replace long topic strings on
  the air), and QoS handshakes on the radio link while speaking MQTT upstream.
- Sleepers use the WILLTUREDMSG/queue mechanism: the gateway holds QoS 1/2 messages
  until the node wakes and polls (or the radio wakes on schedule) — size the gateway
  queue and define overflow policy (drop oldest? alert?) explicitly.
- Keepalive vs duty cycle: the node's wake interval must be < the broker keepalive or
  the broker drops it between wakes; compute both numbers and put them in the config
  table, not in code folklore.
- Topic alias strategy: static aliases for the product's fixed topic set (assigned in
  the device database) beat dynamic negotiation on flaky links.

## Payload encoding and reliability
- Encode with CBOR or a fixed struct + CRC, not JSON, on small nodes: parse cost and
  size differ ~5×; keep the codec pure and shared with the host test tooling →
  c-embedded-testing.
- UDP reliability checklist: idempotent operations (idempotency key or seq), bounded
  retransmit, duplicate suppression by message ID, and a monotonic seq so the server can
  reject replays after a device reboot → c-embedded-fieldbus-serial for the same pattern
  on serial links.
- Backoff with **jitter** on fleet wake-ups: 1000 devices retrying at the same second is
  a self-inflicted outage; spread wake and retry times by a device-hash offset.

## Security and provisioning
- DTLS-PSK per device: unique key derived from the MCU UID in a secure provisioning
  step; store in the protected area, never in plaintext flash if the part has an HSM or
  OTP region → c-nvm-and-storage-embedded, c-crypto-usage.
- Certificate path (where RAM allows): tiny TLS/DTLS-X.509 costs RAM and battery —
  measure before promising it → c-memory-constrained-programming.
- Broker-side: per-device credentials mean per-device ACLs; test the "stolen device"
  revocation path, not just the happy path → c-secure-coding.

## Rules
- Never share one PSK/credential across a fleet; per-device or nothing.
- Never stack a custom retry on top of CoAP CON or MQTT QoS — one reliability layer per
  hop, documented.
- Never trust observe notification order; check instance numbers and resubscribe on
  gaps.
- Never hardcode keepalive/duty numbers that don't appear in the same table together.
- Always test against a real third-party broker/server before hardware soak →
  c-embedded-testing.
- Always rate-limit and jitter device-initiated traffic (retries, wake bursts).

## Done when
- Interop matrix passes: device vs real broker/server (CoAP observe + block-wise, or
  MQTT-SN register/alias/QoS1 + sleeper queue) with a conformance checklist stored.
- Lossy-link soak (≥ 5 % loss injected) shows bounded retries, zero duplicate side
  effects, zero torn payloads (CRC/seq verified).
- Keepalive/duty-cycle table matches measured sleep current and broker behavior →
  c-low-power-design.
- Per-device credentials provisioned and a revocation test demonstrated.
- Encode/decode fully host-tested; on-target memory profile within budget →
  c-memory-constrained-programming.
