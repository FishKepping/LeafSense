# LeafSense Vision

**0.1 in progress.** Start with the [camera commissioning kit](../../vision/README.md). Firmware compilation and synthetic checks have passed. The mounted camera trial and photographic evidence are still outstanding.

Vision is a visible-light monitoring module alongside [LeafSense Thermal](../../README.md). Its first job is to catch open Astrophytum flowers for cross-pollination. A daily report should show which plants opened, including flowers that closed before the report. Monitoring does not depend on thermal hardware.

Start with one corner-mounted Seeed Studio XIAO ESP32S3 Sense in a grow tent. Collect photographs locally on a Raspberry Pi 5 running Home Assistant OS. Support all Astrophytum species and hybrids, including asterias, myriostigma, capricorne, ornatum, coahuilense and caput-medusae, across flower colours. Aim for balanced precision and recall. Verify the field of view before promising coverage.

## Reading order

1. [Roadmap](Roadmap.md) — 0.1 camera trials, first usable capture release at 0.2, read-only plant lookup at 0.3 and confirmed record sync at 0.7.
2. [Field guide](FieldGuide.md) — mounting, coverage evidence, setup wizard and daily use.
3. [Observation model](Observations.md) — plant identity, flowering periods, integration and notifications.
4. [Engineering plan](Engineering.md) — architecture, repository layout, security, retention and contributor checklist.
5. [Validation](Validation.md) — labelling, model evaluation, reliability and acceptance tests.

## Scope decisions

Thermal and Vision share a repository with independent deployment and versioning. Preserve the [thermal release candidate priority](../Roadmap.md). Future code belongs under `vision/`. This plan creates no application scaffolding. The collection remains the lifetime horticultural record. Manual assignment and standalone monitoring must always work. Exclude time-lapses, stored pollen management, per-plant HA entities and automatic photograph transfer to the collection.

## Future environmental research

Preserve timestamped observation history, including non-flowering periods. Defer environmental ingestion and analysis. Available inputs include internal and external air temperature and RH, VPD, lights, fan and extraction state and CO₂. Planned inputs include additional CO₂, soil, air and plant temperatures, airflow in and out, and estimates of plant uptake and soil exchange.

Later map sensor identity, units, calibration, gaps, site and time zone to historical assignments. Compare before, during and after flowering over multiple seasons. Retain aggregates indefinitely with configurable resolution. Consider watering, fertilisation, light exposure, treatment groups and non-flowering controls. Report associations separately from causal claims. Defer prediction, individual flowers, bud and reproductive stages, breeding filters and cross prioritisation.

## Open validation work

Identify the installed sensor and usable image settings. Measure coverage, processing cost, storage headroom and confirmation timing. Validate the collection API and app packaging before depending on either. The provisional timing guards in the observation model need field evidence. No camera, model, app or integration has passed a release gate through this planning work.
