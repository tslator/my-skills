---
name: c-embedded-usb
description: Use when implementing USB on embedded targets. Covers device descriptors and enumeration, endpoints and transfer types, class implementation such as CDC and HID, vendor-specific interfaces, gadget and FunctionFS on Linux targets, power and suspend behavior, protocol analyzer debugging. Not for kernel USB client drivers (see c-kernel-bus-drivers), generic fieldbuses (see c-embedded-fieldbus-serial).
---

# Embedded USB

## Scope
In: device descriptors and enumeration, endpoints and transfer types, CDC/HID class
implementations, vendor-specific interfaces, Linux gadget/FunctionFS, suspend/resume and
power behavior, analyzer-based debugging.
Out (see other skills): kernel drivers for USB host-side devices → c-kernel-bus-drivers,
UART/CAN framing protocols → c-embedded-fieldbus-serial, peripheral driver mechanics →
c-peripheral-drivers, SocketCAN-style userspace I/O → c-device-access-userspace.

## Workflow
1. **Get enumeration working before anything else**: a clean descriptor set, correct
   string descriptors, and a device that survives `GET_DESCRIPTOR` at every request the
   host makes. A sniffer capture of a good enumeration (from a working device) is your
   golden reference → c-embedded-debugging.
2. **Design the endpoint map from the data flows**: control (EP0 always), bulk for
   bursts (firmware transfer, file-like), interrupt for small periodic reports (HID,
   status), isochronous only for real-time streams. Size and poll intervals from the
   bandwidth budget, not defaults.
3. **Implement the class layer against the class spec, not a tutorial**: CDC-ACM has a
   specific notification format and line-coding state machine; HID needs a report
   descriptor that matches your report structs byte-for-byte. Keep the class code a pure
   state machine over (setup packet, data) so it is host-testable → c-embedded-testing.
4. **On Linux targets, use gadget configfs / FunctionFS** rather than a userspace stack:
   compose the gadget from functions (acm, hid, ffs), and put application logic in a
   FunctionFS daemon → c-embedded-linux-integration for image wiring.
5. **Handle suspend/resume and remote wakeup explicitly**: bus suspend IRQ → gate clocks
   and remember state → c-low-power-design; resume must restore endpoint state exactly,
   or the host sees a device that "disconnects randomly".
6. **Verify**: enumeration on three hosts (Windows/macOS/Linux — they differ in
   strictness), class-specific smoke tests (terminal for CDC, report dump for HID),
   suspend/resume cycling, and a sniffer capture showing zero retries or malformed
   packets → c-embedded-testing.

## Descriptor and enumeration essentials
- Descriptor chain: device → config → interfaces → endpoints; `bLength`/`bDescriptorType`
  errors are the #1 enumeration failure, and Windows fails where Linux tolerates.
- `bMaxPacketSize0`, and the config `bmAttributes` bits (self-powered, remote wakeup) must
  match reality; a self-powered claim without the VBUS sensing to back it breaks bus
  enumeration on hubs.
- String descriptors: LANGID handling and the serial number — a missing or non-unique
  serial is why devices "conflict" after replacement; generate from the MCU UID →
  c-microcontroller-fundamentals.
- Enumeration states (attached → powered → default → addressed → configured) are driven by
  the host; your stack must answer correctly in the addressed state before SET_CONFIGURATION
  or Windows gives "device descriptor request failed".

## Endpoint and transfer patterns
| Type | Use | Failure mode when misused |
|---|---|---|
| Control EP0 | descriptors, class requests | stalling mid-data without clearing halt |
| Bulk | large tolerant transfers | expecting latency guarantees |
| Interrupt | HID reports, small periodic | poll interval too slow → laggy UI |
| Isochronous | audio/video | no retransmit — design for loss |
- STALL/NACK discipline: NACK while busy (fine), STALL only for real errors, and always
  handle CLEAR_FEATURE(HALT) to recover — a stuck-stall endpoint looks like a dead device.
- Double-buffer endpoints (or ping-pong RAM) for bulk RX or throughput halves →
  c-embedded-interrupts-and-dma for the buffer handoff pattern.

## Class implementations
- **CDC-ACM (virtual COM)**: two interfaces (CDC control + CDC data); line-coding state
  machine; send SERIAL_STATE notifications for break/dial-out. Great for a debug console,
  but the host side re-enumerates as a modem on some OSes — test that path.
- **HID**: the report descriptor is the contract — write it, then generate the C structs
  from it (or vice versa) so they cannot drift; fixed vs variable items and report IDs
  are where OS-specific bugs live.
- **Vendor-specific (bulk-only)**: simplest and most flexible; you own framing, so reuse
  the SEQ/CRC framing discipline from c-embedded-fieldbus-serial and ship a host library
  (libusb) so tests can drive it → c-embedded-testing.
- Composite devices (CDC + HID + vendor): interface numbers and IADs must be exact;
  test every OS — Linux is forgiving, Windows is not.

## Linux targets: gadget and FunctionFS
```bash
# configfs gadget with an ACM console + vendor function
cd /sys/kernel/config/usb_gadget/g1 && idVendor=0x1d6b idProduct=0x0101
echo 0x1 > strings/strings.0/bLanguageString   # etc., then:
echo acm.GS0 > configs/c.1/ && echo ffs.usb0 > configs/c.1/
echo $udc_name > UDC
```
- FunctionFS: mount `-o dev,functions=...`, the daemon opens the endpoint files and
  implements the function's data path; descriptors live in the daemon's `descriptors`
  file → c-device-access-userspace for the file I/O, c-system-services for daemon
  lifecycle.
- Gadget composition belongs in the image build (overlay script or recipe) so every
  board boots with the same gadget → c-embedded-linux-integration.

## Power and suspend
- Bus-powered devices must stay under 100 mA until SET_CONFIGURATION, then declare and
  honor `bMaxPower` — exceeding it is a field-destroyed-hubs bug, not a soft rule →
  c-low-power-design for measurement.
- Suspend: stop SOF processing, gate clocks, keep a wake source on VBUS detach and resume
  IRQs; deep-sleeping through suspend without restoring PLL/endpoint state on resume is
  the classic "works until left plugged overnight" bug.
- Remote wakeup only if declared in `bmAttributes`, and only after ≥ 5 ms of suspend per
  spec — hosts reject rude wakeups.

## Rules
- Never ship without a sniffer capture of a clean enumeration and one per class smoke
  test → c-embedded-debugging.
- Never hand-edit report/endpoint descriptors in two places; one source of truth.
- Never STALL an endpoint without a CLEAR_FEATURE recovery path exercised in tests.
- Never exceed declared `bMaxPower` at any measured moment (avg and peak).
- Always test on Windows, macOS, and Linux plus a hub — strictness differs.
- Always handle suspend/resume before shipping battery-powered devices →
  c-low-power-design.

## Done when
- Enumeration clean on three OSes and through a hub; sniffer capture shows no retries.
- Class smoke tests pass (CDC terminal round-trip, HID report in/out, vendor bulk soak).
- Suspend/resume and remote wakeup verified; bus current measured under the declared
  `bMaxPower` → c-low-power-design.
- Gadget/FunctionFS (if used) composes automatically at boot from the image →
  c-embedded-linux-integration.
- Error paths (cable pull mid-transfer, host reset mid-enumeration) recover cleanly.
