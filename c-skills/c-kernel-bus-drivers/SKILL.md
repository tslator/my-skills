---
name: c-kernel-bus-drivers
description: Use when writing drivers attached to a bus subsystem. Covers I2C and SPI client drivers, regmap usage, PCI enumeration, BARs and MSI, USB device and class drivers, device IDs and module aliasing, suspend and resume hooks per bus. Not for userspace bus access (see c-device-access-userspace), device tree binding mechanics (see c-kernel-platform-drivers), MCU-side bus drivers (see c-peripheral-drivers).
---

# Kernel Bus Drivers

## Scope
In: I2C/SPI client drivers, regmap, PCI (enumeration, BARs, MSI), USB device/class drivers,
device ID tables and aliasing, per-bus suspend/resume plumbing.
Out (see other skills): userspace i2c-dev/spidev → c-device-access-userspace, DT binding
authoring → c-kernel-platform-drivers, MCU bus masters → c-peripheral-drivers, subsystem
consumer APIs → c-kernel-subsystem-frameworks, DMA → c-kernel-memory-and-dma.

## Workflow
1. **Register a client driver, never a bus**: your code attaches to the I2C/SPI/PCI/USB
   core that already exists; if you think you need a new bus, stop and talk to the
   subsystem maintainer.
2. **Provide the right ID table for every environment you ship**: `of_match_table` for DT
   boards, `id_table` for ACPI/board-file/probing — `MODULE_DEVICE_TABLE` on each so
   modalias packaging works → c-kernel-platform-drivers.
3. **Use regmap for register access** on I2C/SPI/SPI-like devices: caching, bulk reads,
   and debugfs register dumps come free → c-kernel-subsystem-frameworks.
4. **Claim resources through the bus API**: `pci_enable_device` + `pci_request_regions` +
   `pci_iomap` (or devm_ variants); `usb_driver` probe gives you interfaces — claim only
   the ones your `id_table` matched.
5. **Wire PM through the bus macros** (`SET_SYSTEM_SLEEP_PM_OPS`, bus-specific helpers)
   rather than hand-rolling suspend fields → c-kernel-power-management-clocks.
6. **Verify**: hot-plug cycle (USB) or bind/unbind cycle (platform/PCI) ten times;
   `lsusb -t`/`lspci -k`/`i2cdetect -l` show correct driver binding; no leaks in kmemleak.

## I2C and SPI clients
```c
static int foo_probe(struct i2c_client *c)
{
    struct regmap *regm = devm_regmap_init_i2c(c, &foo_regmap_cfg);
    if (IS_ERR(regm))
        return PTR_ERR(regm);
    return foo_init_with_regmap(c, regm);
}
static const struct i2c_device_id foo_id[] = {
    { "foo-v1", FOO_V1 }, { "foo-v2", FOO_V2 }, { }
};
MODULE_DEVICE_TABLE(i2c, foo_id);
module_i2c_driver(foo_driver);   /* SPI: spi_driver + module_spi_driver, same shape */
```
- I2C clients get no IRQ until the adapter is up — probe deferral is normal →
  c-kernel-platform-drivers. SPI adds mode bits (`CPOL/CPHA`, max_hz) owned by the
  controller DT node, not your driver.
- regmap config: set `reg_bits`/`val_bits`, `volatile_reg` for status registers (cache
  correctness), `max_register` to bound debugfs dumps.

## PCI
```c
static int foo_probe(struct pci_dev *pdev, const struct pci_device_id *id)
{
    int err = pcim_enable_device(pdev);            /* devm-style PCI variants exist */
    if (err)
        return err;
    void __iomem *bar = pcim_iomap_region(pdev, 0, "foo");  /* or pci_iomap */
    if (IS_ERR(bar))
        return PTR_ERR(bar);
    pci_set_master(pdev);
    err = pci_alloc_irq_vectors(pdev, 1, 4, PCI_IRQ_MSI | PCI_IRQ_MSIX);
    if (err < 0)
        err = devm_request_irq(&pdev->dev, pdev->irq, foo_irq, IRQF_SHARED, "foo", fs);
    return err;
}
static const struct pci_device_id foo_pci_ids[] = {
    { PCI_DEVICE(VENDOR_ID, DEVICE_ID) }, { }
};
MODULE_DEVICE_TABLE(pci, foo_pci_ids);
```
- Legacy shared interrupts need `IRQF_SHARED` and a handler that can prove "not mine"
  quickly → c-kernel-interrupts-and-deferred-work.
- DMA masks: `dma_set_mask_and_coherent(&pdev->dev, DMA_BIT_MASK(64))` before any mapping →
  c-kernel-memory-and-dma. BAR sizing/enabling is the core's job — never poke config space
  by hand outside quirk code.

## USB
- Match on class/subclass/protocol or vendor/product in `usb_device_id`; `probe` receives
  an interface — call `usb_set_intfdata`, claim endpoints from the descriptor (never
  hardcode endpoint numbers).
- All URB buffers must be **DMA-safe** (never stack-allocated); use `usb_alloc_urb` +
  `usb_alloc_coherent`/`usb_anchor_urb` and `usb_kill_anchored_urbs` in disconnect →
  c-kernel-memory-and-dma.
- Prefer a class driver (`usbnet`, `cdc-acm`, `uvc`) plus a quirk over a new driver; write
  a `usb_driver` only when no class fits.
- Hot-unplug is guaranteed: disconnect must work at any moment, including mid-transfer.

## Rules
- Never hardcode bus addresses, IRQs, or endpoints; everything comes from DT, descriptors,
  or enumeration.
- Never omit `MODULE_DEVICE_TABLE` on a loadable bus driver — packaging depends on it.
- Never hand-roll register I/O when regmap covers the bus; never cache volatile registers.
- Never allocate URB or DMA buffers on the stack.
- Never leave PCI bus mastering or device clocks enabled after remove →
  c-kernel-power-management-clocks.
- Always handle device removal during probe failure paths (goto-unwind discipline).

## Done when
- Bind/unbind (or plug/unplug) cycles 10× with kmemleak and dmesg clean →
  c-kernel-debugging-tracing.
- `lspci -k` / `lsusb -t` / `i2cdetect -r` show the driver attached where expected.
- regmap debugfs shows sane register values; volatile regs are marked.
- MSI/MSI-X vectors allocated when the device supports them (fallback path also tested).
- Suspend/resume round-trip leaves the device functional (pm_test on the device if the
  kernel supports it).
