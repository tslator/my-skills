---
name: c-kernel-platform-drivers
description: Use when binding a driver to SoC hardware. Covers platform_driver and of_match tables, device tree bindings and properties, parsing interrupts, clocks, regulators, and GPIO phandles, probe deferral and managed resources, overlays for board variants, documenting bindings. Not for bus-specific drivers (see c-kernel-bus-drivers), module build plumbing (see c-kernel-module-basics), runtime PM design (see c-kernel-power-management-clocks).
---

# Kernel Platform Drivers

## Scope
In: `platform_driver` binding, of_match tables, device-tree bindings and property parsing,
phandles (irq/clock/regulator/gpio), probe deferral, managed resources, overlays, binding
documentation.
Out (see other skills): I2C/SPI/PCI/USB client drivers → c-kernel-bus-drivers, Kbuild and
module mechanics → c-kernel-module-basics, PM callbacks detail →
c-kernel-power-management-clocks, subsystem APIs (IIO etc.) → c-kernel-subsystem-frameworks.

## Workflow
1. **Write or extend the binding first**: find the schema in
   `Documentation/devicetree/bindings/`, copy the closest match, and validate with
   `dt_binding_check` / `dtschema`. An undocumented binding is a rejected binding.
2. **Match on compatible, never on node name or address**: the `of_match_table` is the ABI
   between firmware and driver; `driver.of_match_table` + `MODULE_DEVICE_TABLE(of, ...)`
   so module autoloading works.
3. **Parse everything in probe with devm_ calls** (below); return `-EPROBE_DEFER` whenever
   a supplier (clock, regulator, bus) is not ready — the core retries; a hard failure at
   probe because "the I2C adapter is a module" is the classic boot race.
4. **Keep `struct device *dev` as the anchor**: `dev_*()` logging, `dev_get_drvdata` to
   recover your state, `devm_` for lifetime → c-kernel-memory-and-dma.
5. **Board variants via overlays**: base SoC dtsi stays untouched; per-board `.dts` or
   `.dtso` overlay enables the node and sets properties — never fork the vendor dts.
6. **Verify**: `cat /sys/bus/platform/drivers/foo/` shows bound devices,
   `dmesg | grep foo` shows probe success (no `-EPROBE_DEFER` loops), and unbind/rebind via
   sysfs completes cleanly.

## Driver skeleton
```c
static const struct of_device_id foo_of_match[] = {
    { .compatible = "vendor,foo-v1" },
    { .compatible = "vendor,foo-v2", .data = (void *)FOO_V2 },
    { }
};
MODULE_DEVICE_TABLE(of, foo_of_match);

static int foo_probe(struct platform_device *pdev)
{
    struct device *dev = &pdev->dev;
    struct foo_dev *fs;
    const struct of_device_id *id = of_match_device(foo_of_match, dev);

    fs = devm_kzalloc(dev, sizeof(*fs), GFP_KERNEL);
    if (!fs)
        return -ENOMEM;
    fs->base = devm_platform_ioremap_resource(pdev, 0);   /* regs, resource 0 */
    if (IS_ERR(fs->base))
        return PTR_ERR(fs->base);
    fs->irq = platform_get_irq(pdev, 0);                  /* -EPROBE_DEFER aware */
    if (fs->irq < 0)
        return fs->irq;
    platform_set_drvdata(pdev, fs);
    return foo_hw_init(fs, id->data);
}

static struct platform_driver foo_driver = {
    .probe  = foo_probe,
    .remove = foo_remove,          /* or .remove_new with void return on new kernels */
    .driver = {
        .name = "foo",
        .of_match_table = foo_of_match,
        .pm = pm_ptr(&foo_pm_ops), /* → c-kernel-power-management-clocks */
    },
};
module_platform_driver(foo_driver);
```

## Device tree in practice
```dts
foo: sensor@4a800000 {
    compatible = "vendor,foo-v2";
    reg = <0x4a800000 0x1000>;
    interrupts-extended = <&gic 0 42 4>;       /* → platform_get_irq */
    clocks = <&clk IMX8MQ_CLK_FOO>;           /* → devm_clk_get / clk_prepare_enable */
    clock-names = "core";
    vdd-supply = <&reg_3v3>;                   /* → regulator_get / regulator_enable */
    reset-gpios = <&gpio3 12 GPIO_ACTIVE_LOW>; /* → devm_gpiod_get */
    status = "okay";
};
```
- Phandle parsing is standardized: `platform_get_irq`, `devm_clk_get(dev, "core")`,
  `devm_regulator_get(dev, "vdd")`, `devm_gpiod_get(dev, "reset", GPIOD_OUT_HIGH)` — each
  returns `-EPROBE_DEFER` while the provider is missing; propagate, do not retry-loop.
- Custom properties: `device_property_read_u32()` (works for DT and ACPI alike) over raw
  `of_property_read_*` when the driver may stay firmware-agnostic.
- Overlays (`.dtso`, `fdtoverlay`, `/configfs/...` or bootloader-applied) carry board
  deltas: enable nodes, set addresses, add `status = "okay"` — the driver must tolerate
  both orders of arrival, which probe deferral already gives you.

## Binding documentation
- One YAML per binding under `Documentation/devicetree/bindings/<bus-or-subsystem>/`;
  `make dt_binding_check DT_SCHEMA_FILES=vendor,foo.yaml` must pass →
  c-kernel-contribution-workflow for submission.
- Properties describe hardware, not driver implementation: no "how my driver polls"
  knobs; behavior switches get names that survive a second driver.

## Rules
- Never match by node name, unit address, or `of_find_node_by_path` string walks.
- Never hard-fail probe on a missing supplier: return `-EPROBE_DEFER` and let the core
  retry; cap nothing with sleep loops.
- Never `ioremap`/`request_irq` by hand when `devm_platform_ioremap_resource` /
  `devm_*` variants exist — managed cleanup is the bug-free path.
- Never put board-specific constants in the driver that belong in the DT as properties.
- Always add `MODULE_DEVICE_TABLE(of, ...)` for loadable builds.
- Always validate bindings with `dt_binding_check` before review.

## Done when
- The driver binds on the target board (`/sys/bus/platform/drivers/foo/` lists the device)
  with zero `-EPROBE_DEFER` messages in a full boot log.
- Unbind/rebind via sysfs works repeatedly with kmemleak clean.
- The binding YAML passes `dt_binding_check` and lives in the right directory.
- Board variants are expressed as overlays/dts only — the driver binary is identical.
- All resources are devm_-managed: the remove function contains no manual frees.
