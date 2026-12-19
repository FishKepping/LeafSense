# Vision delivery plan

Camera trials are in progress. Deploy incrementally from 0.2. At 0.3 verify the collection lookup contract against a test installation. If the API is unavailable, ship manual assignment for evaluation and report lookup as blocked. Writes remain out of scope until 0.7.

## Vision 0.1 — Camera bring-up and physical coverage validation

**In progress.** The [ESPHome configuration and trial tools](../../vision/README.md) are available. Complete the [physical trial record](../../vision/field/Trial.md) before deciding how many cameras are needed.

**Objective** — Establish that the existing camera hardware is suitable.
- ESPHome configuration.
- Camera sensor identification.
- Wi-Fi connectivity.
- JPEG capture.
- Live viewing.
- Camera controls.
- Physical mounting investigation.
- Full-tray coverage testing.
- Minimum flower visibility testing.
- Stability and recovery testing.

**Completion criterion** — Documented photographic evidence establishes which areas of the tray can be reliably monitored and whether additional cameras are necessary.

## Vision 0.2 — Application foundation (first usable release)

**Objective** — Establish the local application.
- Home Assistant app packaging.
- Python backend.
- React frontend.
- SQLite migrations.
- Camera management.
- Scheduled captures.
- Storage management.
- System health.
- Initial automated tests.
- Basic backup and recovery.

**Completion criterion** — Installable application reliably captures and stores photographs on your Raspberry Pi.

## Vision 0.3 — Plant and ROI management

**Objective** — Establish individual plant observations.
- Interactive ROI editor.
- Rectangles, circles, polygons and freehand drawing.
- Adjustable grids.
- Exclusion masks.
- Plant assignments by manual entry or read-only Plant Collection lookup with permanent identity matching and cached plant information.
- Drag-and-drop reassignment.
- Empty ROIs.
- Assignment history.
- Calibration wizard.
- Experimental automatic ROI suggestions.

**Completion criterion** — Approximately 50 plants can be configured and monitored, subject to validated camera coverage.

## Vision 0.4 — Manual observations and datasets

**Objective** — Begin collecting verified flowering data.
- Manual flowering observations.
- Photograph review.
- Flowering history.
- Training annotations.
- Dataset management.
- Portable dataset export.
- Image retention.
- Manual corrections.

**Completion criterion** — A useful labelled dataset can be generated without requiring an operational automatic detector.

## Vision 0.5 — Automatic flower detection

**Objective** — Deliver the first functioning automatic detector.
- Colour analysis.
- Reference image comparison.
- Image differencing.
- Shape and texture analysis.
- Combined detection scoring.
- Image quality validation.
- Temporal confirmation.
- Flowering episode management.
- Manual review workflow.

**Completion criterion** — Demonstrated detection performance against a documented validation dataset, targeting the agreed prototype thresholds.

## Vision 0.6 — Home Assistant integration

**Objective** — Integrate flowering monitoring into everyday use.
- Summary entities.
- Camera health.
- Optional events.
- Daily summary notifications.
- Grow light scheduling.
- Dashboard cards.
- MQTT support where appropriate.
- Dedicated integration development.

**Completion criterion** — Home Assistant provides reliable summary monitoring without creating individual plant entities.

## Vision 0.7 — Plant Collection synchronisation

**Objective** — Establish permanent horticultural records.
- Confirmed flowering synchronisation.
- Offline queues.
- Duplicate prevention.
- Conflict handling.
- Integration diagnostics.
- Optional mobile QR assignment.

**Completion criterion** — Verified flowering records can be transferred without duplication or loss of historical identity.

This milestone will require corresponding development in Plant Collection & Cross.

## Vision 0.8 — Machine learning

**Objective** — Improve detection accuracy using collected data.
- Desktop training tools.
- Dataset validation.
- Initial classifier training.
- Portable model export.
- Raspberry Pi inference.
- Model benchmarking.
- Version management.
- Deployment and rollback.
- Hybrid detector evaluation.

**Completion criterion** — A trained model can be evaluated reproducibly and deployed safely if it improves measured performance.

## Vision 0.9 — Release candidate

**Objective** — Establish reliability and maintainability.
- Extended hardware testing.
- Multiple camera validation.
- Backup and restore verification.
- Storage exhaustion scenarios.
- Camera failure recovery.
- Application updates.
- Clean installation.
- User documentation.
- Performance assessment.

**Completion criterion** — Record results for every release candidate test on the Pi, resolve data loss and identity failures, and document residual limits.

## Vision 1.0 — Stable flower monitoring

**Objective** — Deliver a reliable, documented flower monitoring system suitable for everyday use.

Release criteria would include:
- Agreed mature detection performance demonstrated on representative observations.
- Reliable plant identity management.
- Proven backup and recovery.
- Stable local operation.
- Reproducible installation.
- Documented limitations.
- Tested collection integration.

## Future development
- Individual flower tracking.
- Bud development recognition.
- Additional reproductive stages.
- Environmental correlation.
- Experimental treatment groups.
- Flowering prediction.
- Advanced breeding assistance.
- Shadow mode.
- Image replay.
- Automatic plant movement detection.
- Additional camera hardware.
- Hardware acceleration.
