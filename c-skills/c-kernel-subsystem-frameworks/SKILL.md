---
name: c-kernel-subsystem-frameworks
description: Use when integrating with a kernel subsystem instead of writing a flat driver. Covers IIO for sensors, input and evdev, the GPIO descriptor API, regmap, V4L2 and media, network device drivers and netdev ops, hwmon and thermal, choosing the right subsystem first. Not for ad-hoc char devices (see c-kernel-char-devices), bus enumeration (see c-kernel-bus-drivers), userspace consumers (see c-device-access-userspace).
---

# Kernel Subsystem Frameworks

## Scope
In: choosing and using kernel subsystems — IIO, input/evdev, GPIO descriptors, regmap,
V4L2, netdev drivers, hwmon/thermal — instead of bespoke interfaces.
Out (see other skills): raw char devices → c-kernel-char-devices, bus client mechanics →
c-kernel-bus-drivers, userspace side of these APIs → c-device-access-userspace, DT binding
authoring → c-kernel-platform-drivers.

## Workflow
1. **Choose the subsystem before writing code**: sensors → IIO; buttons/joysticks/keyboards
   → input; digital lines → gpio-cdev; simple sensors/monitors → hwmon; cameras → V4L2;
   NICs → netdev. A subsystem gives you userspace ABI, sysfs, triggers, and review
   acceptance for free; a bespoke char device gives you none → c-kernel-char-devices is the
   last resort.
2. **Find a similar in-tree driver and copy its shape**: `git grep` the subsystem's
   `devm_*_alloc` in `drivers/`; the closest driver is the documentation.
3. **Allocate with the subsystem's device helper** (`devm_iio_device_alloc`,
   `input_allocate_device`, `devm_gpiochip_add_data`) so lifetime and registration are one
   object's story.
4. **Fill only the ops your hardware supports** and let the core synthesize the rest
   (e.g., IIO sw triggers, input auto-repeat); hand-rolled duplicates get rejected in
   review.
5. **Expose configuration the subsystem's way**: IIO buffer/trigger, input properties,
   hwmon sysfs attrs — never a private ioctl for what a framework already models.
6. **Verify from userspace with the standard tools**: `iio_readdev`/`libiio`,
   `evtest`, `gpioinfo`/`gpioget` (libgpiod), `v4l2-ctl --list-devices`, `ethtool -i`,
   `sensors` → c-device-access-userspace.

## Subsystem map
| Hardware | Subsystem | Core call | Userspace face |
|---|---|---|---|
| ADC/IMU/temp sensor | IIO | `devm_iio_device_alloc` + `iio_triggered_buffer_setup` | `/dev/iio:deviceN`, buffer + sysfs |
| Buttons, keys, touch | input | `devm_input_allocate_device` + `input_report_key` | `/dev/input/eventN` (evdev) |
| Digital lines | gpio-cdev | `devm_gpiochip_add_data` + `gpio_desc` API | `/dev/gpiochipN` via libgpiod |
| Temp/fan/voltage monitors | hwmon | `devm_hwmon_device_register_with_info` | `/sys/class/hwmon/...` + `sensors` |
| Camera/video | V4L2 | `v4l2_device` + `video_device` + vb2 queues | `/dev/videoN` |
| Network card | netdev | `alloc_etherdev` + `netdev->ops` | `ip link`, `ethtool` |
| Register access (any bus) | regmap | `devm_regmap_init_i2c/spmi/...` | debugfs register dump |

## Notes per subsystem
- **IIO**: implement `read_raw`/`write_raw` + `scan_direct` channels; use triggered buffers
  for sampling — raw read() on the device is legacy. Timestamps come from the core; do not
  invent your own clock → c-kernel-interrupts-and-deferred-work for trigger IRQs.
- **Input**: declare `input_set_capability`/`__set_bit` for every event you emit; EVIOCGRAB
  semantics and `EV_SYN` reporting are the core's job — always `input_sync` after a batch.
- **GPIO descriptors**: consumers use `devm_gpiod_get(dev, "reset", GPIOD_OUT_HIGH)` and
  `gpiod_set_value_cansleep`; never number GPIOs in code, and never reach for the legacy
  integer API → c-kernel-platform-drivers for the DT side.
- **regmap**: shared across drivers on one chip (MFD cells) via `dev_get_regmap`; bulk
  `regmap_bulk_read` for bursty registers; `regmap_update_bits` for read-modify-write
  atomically under the internal lock → c-kernel-synchronization.
- **V4L2**: use the videobuf2 (vb2) queue helpers for buffers; the media controller graph
  must match the pipeline or `media-ctl` shows a broken topology.
- **netdev**: `netif_napi_add` + NAPI poll for RX; `netif_tx_napi_add` for TX completion;
  `netif_carrier_on/off` for link state; features (`NETIF_F_*`) declared truthfully or
  checksum bugs follow → c-kernel-memory-and-dma for page_pool/DMA.

## Rules
- Never write a bespoke char device for hardware a subsystem already models.
- Never reimplement framework plumbing (buffers, sysfs, event queues) the core provides.
- Never mix subsystems for one function (e.g., GPIO numbers in an input driver) — use the
  descriptor APIs.
- Never skip the subsystem's allocation helper in favor of hand-rolled device lifetime.
- Always declare capabilities truthfully (input bits, netdev features, IIO channels);
  false claims corrupt userspace assumptions.
- Always test with the subsystem's standard userspace tool, not only your own test app.

## Done when
- The standard userspace tool sees the device and exercises every declared capability
  (evtest shows all keys, iio_info lists all channels, sensors reads all labels).
- `ls /sys/class/<subsystem>/` and debugfs show the device with sane values.
- Module remove/unbind while userspace holds the device open is clean (no oops, no leaks).
- No bespoke ioctl or sysfs file duplicates what the framework exposes.
- A review checklist pass confirms the driver matches the shape of its in-tree exemplar.
