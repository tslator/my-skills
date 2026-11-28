---
name: c-peripheral-drivers
description: Use when writing MCU peripheral drivers. Covers GPIO and interrupt configuration, UART, SPI, I2C, ADC, and timer usage, polling versus interrupt-driven transfers, thin hardware abstraction and mockable seams, datasheet timing and errata, driver state and error reporting. Not for kernel bus drivers (see c-kernel-bus-drivers), userspace device access (see c-device-access-userspace), DMA design (see c-embedded-interrupts-and-dma).
---

# Peripheral Drivers

## Scope
In: GPIO/IRQ setup, UART/SPI/I2C/ADC/timer usage, polling vs interrupt transfers, thin
mockable HAL, datasheet timing and errata, driver state and error reporting.
Out (see other skills): Linux bus drivers → c-kernel-bus-drivers, userspace /dev access →
c-device-access-userspace, DMA channels and double buffering →
c-embedded-interrupts-and-dma, register/clock fundamentals →
c-microcontroller-fundamentals, protocol layers above the driver →
c-embedded-fieldbus-serial.

## Workflow
1. **Read the datasheet block diagram and timing tables first** — transfer modes, required
   sequences (dummy reads, unlock orders), and the errata entries for this peripheral →
   c-microcontroller-fundamentals. Write the driver against the sequence, not folklore.
2. **One driver = one file pair + one HAL seam**: public API in terms of the device
   (init/read/write/ctl), vendor register access confined to the driver's `.c`; the HAL
   interface (or Zephyr driver API) is the mockable seam for host tests →
   c-embedded-testing.
3. **Pick the transfer model by rate**: polling for short bursts (µs-scale, e.g., sensor
   register reads); interrupt-driven for streams (UART RX, high-rate ADC); DMA for bulk →
   c-embedded-interrupts-and-dma. A driver supports one model well rather than three
   badly.
4. **Model state explicitly**: `IDLE/BUSY/ERROR` per driver instance; every public call
   checks state and returns a typed error (`ERR_TIMEOUT`, `ERR_NACK`, `ERR_BUSY`) — never
   silent failure, never `assert` in field code → c-error-handling for the taxonomy habit.
5. **Timeouts on every wait loop**: `while (!(SR & RXNE))` without a deadline is a hang
   waiting for a broken cable; use a tick or cycle budget and return `ERR_TIMEOUT`.
6. **Verify**: host unit tests against the mock (sequences, error paths), then on-target
   loopback tests (UART TX→RX, SPI master loopback, I2C probe scan) and a logic-analyzer
   capture matching the datasheet timing diagram → c-embedded-debugging.

## Per-peripheral notes
- **GPIO**: configure via MODER/PUPDR equivalents once at init; runtime changes go through
  atomic set/clear registers (BSRR) to avoid RMW races with ISRs →
  c-microcontroller-fundamentals. External-interrupt lines: configure EXTI + NVIC priority
  together → c-embedded-interrupts-and-dma.
- **UART**: baud from the actual peripheral clock (verify after clock changes →
  c-microcontroller-fundamentals); enable FIFO if present; RX overrun flag must be read
  and cleared per the RM sequence or RX wedges silently. RS-485 direction pin toggles in
  the TX-complete ISR, not in the loop.
- **SPI**: clock polarity/phase per the slave's datasheet mode; CS is software GPIO with
  setup/hold timing unless hardware NSS timing is proven; transfers are full-duplex —
  "write" that ignores received bytes is how garbage gets accepted.
- **I2C**: always handle NACK (`ERR_NACK` up, never retry forever); clock-stretch timeouts;
  on bus hangs (SDA stuck low) issue the 9-clock unlock sequence and report `ERR_BUS` →
  recovery belongs in the driver, not the caller. Repeated-start needs the right restart
  primitive, not stop+start.
- **ADC**: power-up + calibration sequence per RM; sample time vs source impedance from
  the datasheet table; multi-channel scans via sequencer + DMA →
  c-embedded-interrupts-and-dma; reference noise is a board issue — measure before
  software-filtering around it.
- **Timers**: one owner per timer (PWM vs tick vs capture — never share implicitly);
  period/ARR changes need the update-event sequence or you get a one-cycle glitch.

## The HAL seam
```c
/* hal/uart.h — what the app layer sees */
typedef struct uart_dev uart_dev_t;
int  uart_write(uart_dev_t *u, const uint8_t *buf, size_t n);   /* → ERR_* codes */
int  uart_read(uart_dev_t *u, uint8_t *buf, size_t cap);        /* bytes or -ERR */
/* hal/uart.h is implemented by drivers/stm32_uart.c and by tests/mock_uart.c */
```
- Keep the seam thin and synchronous-looking; async completion is a callback/queue the
  driver exposes, not a hidden thread → c-bare-metal-scheduling, c-rtos-development.
- Mocks record call sequences so host tests assert "the driver wrote CR1 before DR",
  catching sequence bugs without hardware → c-embedded-testing.

## Rules
- Never let app code reach vendor headers or registers; the driver owns them all.
- Never wait on a hardware flag without a timeout and a typed error return.
- Never ignore an I2C NACK or SPI-received garbage "because it works on the bench".
- Never RMW shared registers from both ISR and task without the atomic path →
  c-microcontroller-fundamentals.
- Always cite the datasheet/errata line in comments where a sequence looks magical.
- Always return driver errors to the caller; log-and-swallow hides field failures →
  c-embedded-debugging (ring-buffer logs).

## Done when
- Host tests cover init sequence, each error path (NACK, timeout, overrun), and pass in
  CI with the mock → c-embedded-testing.
- On-target loopback test passes; logic-analyzer capture matches the datasheet timing
  diagram (baud within tolerance, CS/hold times met).
- Every public call returns typed errors; grep shows no infinite flag-waits, no asserts.
- Bus-recovery path (I2C 9-clock, UART re-sync) demonstrated on hardware.
- The driver compiles for host and target from one source (vendor access isolated).
