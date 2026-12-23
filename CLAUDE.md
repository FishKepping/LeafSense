# LeafSense

Thermal plant monitoring: an AMG8833 8×8 sensor on an ESP32 (ESPHome), shown in a custom Home Assistant card. C++17 core and driver, Python ESPHome glue, plain-JavaScript card.

## Build and test

```sh
cmake -S . -B build -DLEAFSENSE_BUILD_TESTS=ON   # first run downloads Catch2 from GitHub
cmake --build build --parallel
ctest --test-dir build --output-on-failure
ctest --test-dir build -R telemetry --output-on-failure   # subset
```

- Card tests: open `homeassistant/tests/leafsense-thermal-card.test.html` in a browser; the page title becomes PASSED or FAILED.
- There is no native app to run. The firmware is built with ESPHome from `leafsense-amg8833.yaml`, which pulls the package and component from GitHub `main`, so local edits are not picked up unless you point `external_components` at the local `components/` directory.
- There is no CI; run the tests yourself.

## Layout

- `leafsense-core/`: platform-independent frames, filters, calibration, ROI, measurement channels, packets
- `drivers/amg8833/`: sensor driver behind the `Amg8833Bus` interface; recovery, snapshots, telemetry
- `components/leafsense_amg8833/`: the ESPHome component that ships
- `packages/`: ESPHome package with entities and calibration controls
- `homeassistant/`: card (`www/`), dashboard YAML, card tests
- `firmware/esphome/`: older component copy, used only by `examples/esphome/*_milestone_*.yaml`
- `docs/`: start with `Architecture.md`, `Development.md`, `Testing.md`

## Keep the copies in sync

`components/leafsense_amg8833/` holds flattened copies of the core and driver sources, maintained by hand:

- `leafsense-core/src/roi/polygon_roi.cpp` → `core_roi_polygon_roi_cpp.cpp`
- `drivers/amg8833/src/amg8833_driver.cpp` → `driver_amg8833_driver_cpp.cpp`
- headers keep their names, with flat includes (`"polygon_roi.h"`)

Native tests cover only the originals, so make each core or driver change in both places. The `core_processing_*` files exist only in the component and have no native tests.

## Conventions

- No ESPHome or Arduino dependencies in core or driver code; hardware access goes through interfaces.
- Fixed-size containers; avoid heap allocation in capture paths.
- Four-space indent, opening braces on their own line, Doxygen comments on public APIs. Treat new compiler warnings as defects.
- Temperatures are Celsius everywhere; only the card converts for display. Report unavailable data explicitly, never as zero.
- Cover failure and recovery paths in tests, not just the happy path.
- Add an entry under `Unreleased` in `CHANGELOG.md` and update affected docs.
- Say what was actually verified (native tests, ESP32 compile, real hardware); never claim untested hardware behaviour.
- Commit messages describe behaviour ("Preserve frame availability when interrupt-map read fails").
- Never commit `secrets.yaml`.
