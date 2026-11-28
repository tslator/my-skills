---
name: c-embedded-fieldbus-serial
description: Use when implementing industrial and serial link protocols. Covers CAN and CAN FD framing, arbitration and error handling, SocketCAN on Linux, Modbus RTU and TCP, custom framing with CRC and escaping, timeouts and retransmission, bus timing budgets, conformance testing. Not for Ethernet and socket programming (see c-network-programming), constrained IoT application protocols (see c-constrained-network-protocols), UART driver mechanics (see c-peripheral-drivers).
---

# Fieldbus and Serial Protocols

## Scope
In: CAN/CAN FD framing and error handling, SocketCAN, Modbus RTU/TCP, custom framing with
CRC/escaping, timeouts and retransmission, bus timing budgets, conformance testing.
Out (see other skills): TCP/IP sockets → c-network-programming, CoAP/MQTT-SN layer →
c-constrained-network-protocols, UART peripheral mechanics → c-peripheral-drivers,
Linux userspace socket scaling → c-event-driven-io.

## Workflow
1. **Fix the timing budget before coding**: bit rate, sample point, propagation segment
   (CAN); max inter-frame gap, response timeout, turnaround (Modbus). Write the numbers
   down; every timeout in the code traces back to this table.
2. **Use the hardware controller's framing where it exists**: CAN peripheral mailboxes or
   SocketCAN on Linux hosts — bit-level bit-banging is a last resort → c-peripheral-drivers
   for the controller driver, c-device-access-userspace for SocketCAN setup.
3. **Implement the frame layer as a pure function set** (encode/decode/CRC/escape) with no
   I/O — host-testable → c-embedded-testing; the transport (UART/CAN/RS-485 direction) is
   injected.
4. **Handle the error half properly from day one**: CRC-fail counters, bus-off/recovery
   policy (CAN), exception codes (Modbus), timeout + bounded retry with backoff, and a
   defined "link dead" state that upper layers can see.
5. **Respect turnaround and inter-frame rules**: RS-485 direction flip after the TX-complete
   interrupt (not after the last write → c-peripheral-drivers); Modbus 3.5-char silent
   interval; CAN error-frame etiquette — a chatty retry on a dead bus makes it deader.
6. **Verify**: loopback bench (two nodes + terminator), error injection (corrupt a byte,
   unplug a pair, NACK a slave), bus analyzer capture compared to spec timing, and a
   conformance checklist per protocol → c-embedded-testing.

## CAN and CAN FD
- Standard/extended IDs, RTR, DLC ≤ 8; CAN FD adds BRS/CRC-17 and up to 64 bytes — decide
  the variant per network and pin it in the device database.
- Bit timing: e.g., 500 kbit @ 80 % sample point → derive SJW/TS1/TS2 from the CAN clock
  and verify with a measured capture; sample-point drift across nodes shows as sporadic
  error frames under temperature → c-microcontroller-fundamentals.
- Error handling: watch TEC/REC, enter bus-off recovery with a delay (no instant rejoin
  storms), and count error frames — a node flooding error frames is usually clocked wrong,
  not the cable's fault.
- SocketCAN (Linux side): `candump`/`cansend` for smoke tests, `ip link set can0 type can
  bitrate 500000 sample-point 0.8` → c-device-access-userspace; filters via
  `CAN_RAW_FILTER`; never busy-poll `read()` — it is pollable → c-event-driven-io.

## Modbus RTU and TCP
- RTU: function codes, register ranges (coil/discrete/input/holding), exception responses
  (0x80+code), and the **3.5 t_char silent interval** as the frame delimiter — at low
  baud, timer granularity makes this the classic bug → c-peripheral-drivers.
- TCP: MBAP header (transaction id, length, unit id) replaces CRC; one outstanding
  request per connection unless the server proves otherwise; transaction id matching is
  your re-sync after timeouts.
- Master timeouts: response timeout > worst-case slave latency from the budget table;
  retries bounded (≤ 3) then declare link-dead; gateways must not retry storms downstream.
- Address discipline: 4xxxx vs 0-based conventions bite integrators — document which your
  map uses in the protocol doc, not in tribal knowledge.

## Custom framing
```
SOF | LEN | SEQ | TYPE | PAYLOAD... | CRC16
```
- CRC over everything before it (incl. LEN); CRC-16-CCITT or CRC-32 via table — never a
  checksum-of-bytes sum for anything that crosses a connector → c-secure-coding for the
  threat framing.
- Escape SOF/CRC-lookalike bytes in payload (SLIP-style) or length-prefix strictly;
  resynchronization after corruption: scan for SOF, require CRC pass twice before
  declaring sync.
- SEQ numbers detect lost/dup frames; pair with a bounded retransmit policy (timeout ×
  attempts) and a dead-link signal → c-constrained-network-protocols if the link is UDP.
- Keep the decoder a state machine over bytes (no "wait for full frame then parse") so it
  works on any transport and is host-testable byte-by-byte → c-embedded-testing.

## Rules
- Never bit-bang a protocol a peripheral implements (CAN, UART) without a measured reason.
- Never retry forever on timeout; every retry policy is bounded and feeds a dead-link state.
- Never flip RS-485 direction from the write path; only from TX-complete.
- Never accept a frame on CRC pass alone if LEN/TYPE are unchecked (CRC collisions exist).
- Always terminate CAN (120 Ω both ends) and verify with a scope capture before debugging
  "software problems".
- Always keep encode/decode pure and host-tested; transport injected, not baked in.

## Done when
- Timing budget table exists; every timeout constant in code cites a row from it.
- Error-injection suite (corrupt byte, NACK, bus unplug, bus-off) passes and counters
  increment as designed → c-embedded-testing.
- Bus-analyzer capture matches spec timing (sample point, inter-frame gaps, 3.5-char).
- Two-node soak (≥ 24 h, error counters flat, zero torn frames after CRC/SEQ checks).
- Conformance checklist per protocol completed and stored with the test logs.
