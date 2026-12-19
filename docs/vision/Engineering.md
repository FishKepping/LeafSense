# Engineering and operations plan

## Boundaries and delivery

Keep future implementation under `vision/`. Introduce shared code only when reuse is demonstrated. Preserve the [thermal architecture](../Architecture.md), firmware, six channels, test targets and release tags.

| Future path under vision/ | Responsibility |
|---|---|
| app/backend/ | Python FastAPI service, scheduling, camera adapters, processing, review, sync and health |
| app/frontend/ | Locally bundled React, TypeScript and accessible canvas tools |
| app/migrations/ | Ordered SQLite revisions and upgrade checks |
| app/Dockerfile and app/config.yaml | Proposed Home Assistant OS packaging, validate before shipping |
| cameras/esphome/ and cameras/profiles/ | XIAO configuration and adapter capabilities |
| integration/custom_components/ | Home Assistant integration |
| training/{datasets,evaluation,scripts}/ | Dataset tooling, evaluation and desktop training, no private samples |
| tests/{unit,integration,regression,fixtures}/ and tools/ | Automated checks, synthetic fixtures and diagnostics |

Start with one app on the Raspberry Pi 5. A camera adapter reports identity, controls, supported resolutions and health, returns timestamped JPEGs and optionally provides preview. Start with XIAO and saved stills for tests. Alternative HTTP, IP and Pi camera adapters can follow. Prefer ESPHome and document measured blockers before changing firmware. No dependency on a thermal node.

Use a bounded queue and serialise access per camera. Assign a unique slot before acquisition. Store the original once via a temporary file and atomic rename, then commit metadata and processing status. Reconcile abandoned files or missing images after interruption. Resume unfinished work idempotently. Surface queue depth, skipped slots, last error, latency and last good frame. Limit expensive background jobs during capture.

## Local storage

Use SQLite under persistent app data with versioned migrations and consistent snapshots. Keep images, models, configuration and exports in separate directories. Measure actual free space on the reported 94 GB microSD installation. Estimate routine bytes as cameras × daily captures × measured mean JPEG bytes × days. At 12 hours and 500 kB per capture, one camera uses 720 MB per 30 days before protected files, database and backups.

| Class | Configurable default |
|---|---|
| Routine originals | 30 days |
| Daily representative | 12 months |
| Confirmed flowering evidence, labelled training images and selected hard negatives | Indefinite |
| Observations, assignment history and future environmental aggregates | Indefinite |
| Diagnostic logs | 14 days |
| Temporary processing files / live preview | Remove after processing / never archive |

Longest applicable protection wins. Pin evidence before routine expiry. Preserve geometry and metadata for expired images. Batch noncritical writes and rotate logs. Set warning and critical reserves from measured usage. Warn in health and digest, prune expired routine data first, suspend optional archiving and continue detection where feasible. Explicitly report missing evidence. Never silently purge protected history.

Support Home Assistant backups and app export/import with optional image exclusion. Include schema, versions, IDs, checksums and an omitted-file manifest. Preview restores in isolation with external sends disabled. Check row counts, image links, assignments, pending sync and model loading before switching. Back up before upgrades. For NVMe migration stop writers, restore and verify on the new volume, retain the old copy for rollback and activate only one sender. Network storage is future work.

## Deployment and access

Deliver a local-install ZIP first. Validate the extracted app directory and discovery on a clean Home Assistant OS installation. Add repository installation later. Use [Ingress](https://contributors.home-assistant.io/apps/guides/ingress/) by default and test nested routes. Optional direct LAN access requires independent authentication. Start single-user and leave room for roles. Restrict camera access to trusted hosts, verify transport protections, avoid public ports, scope integration credentials and redact diagnostics. Bundle assets and models for offline operation. Verify with WAN disconnected.

## Contribution checklist for developers and coding agents

1. Read the [project charter](../PROJECT_CHARTER.md), [development guide](../Development.md) and milestone scope. Keep thermal release work independent. Do not change the collection repository as part of Vision work.
2. Version Vision independently with semantic versions and tags such as `vision-v0.2.0`. Track camera profiles, HA integration and models independently as needed. Record API major version, integer migration revision and compatible combinations.
3. Add regression tests before changing identity, retention or event rules. Include migration fixtures, restore steps and rollback notes. Never commit credentials, private photos, operational databases or private datasets.
4. Use GitHub Actions for Python tests, frontend and API tests, synthetic image regression, migrations, configuration and dependency checks, packaging and release ZIP inspection. Run existing [thermal tests](../Testing.md) for shared changes.
5. Record tested versions, commands, results, hardware evidence and gaps. Distinguish planned, implemented, bench-tested and field-validated features. Update docs and compatibility notes in the same change.
