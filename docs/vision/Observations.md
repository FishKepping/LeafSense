# Observation model and integration contracts

These are proposed logical records and behaviours. No deployed API or migration is implied.

## Identity and evidence

| Record | Required relationships and invariants |
|---|---|
| Plant reference | Stable local key, optional unique collection internal ID, cached editable display ID and name. Never match solely on display text. |
| View | Camera profile, ROI revision, geometry, exclusions, plant, primary/secondary role and half-open validity interval. Empty regions have no active plant. |
| Capture | Camera, unique scheduled slot, actual UTC time, light state, orientation, quality, image reference and retention class. Preserve metadata after expiry. |
| Observation | Capture, historical view, plant, detector/version, score, result and reason. Preserve the original when reviewed. |
| Review | Append reviewer, time, prior revision, decision, corrected value and notes. Support manual events without images and uncertain time bounds. |
| Opening period | Plant, first and last positive times, closure evidence and parent episode. Distinguish observed times from estimated boundaries. |
| Episode | Stable ID, plant, periods, state, review status, optional manual count and sync revision. Individual biological flower identity is deferred. |
| Outbox | Episode ID plus revision, payload, attempts, next retry, remote ID, acknowledgement and conflict state. |

Store UTC and display in the configured local timezone. Pin the assignment at capture time even if processing occurs after reassignment. Archive historical mappings. A photograph can support many observations without duplicating files.

## From frames to episodes

Capture every 15 minutes by default. Support continuous, fixed schedule and Home Assistant grow-light state. A missing light state must be visible as a scheduling fault. Do not infer closure during darkness.

1. Classify each view as OPEN_FLOWER, NO_OPEN_FLOWER, UNCERTAIN, OBSTRUCTED, INVALID_IMAGE or UNAVAILABLE. Only decisive usable results vote. Keep review status separate as UNREVIEWED, CONFIRMED, REJECTED or CORRECTED.
2. Combine simultaneous views into one plant vote per slot. Proposed rule: use primary when usable, fall back to a validated secondary, and route conflicting decisive views to review. Two cameras cannot supply two successive votes.
3. Move INACTIVE to CANDIDATE on the first positive. Two positives among three valid captures establish ACTIVE. Preserve first sighting. Expire stale evidence and return to inactive when the candidate ages out. Proposed initial maximum span is three scheduled intervals. Validate before release.
4. Two consecutive valid negatives establish TEMPORARILY_CLOSED. A positive resets the negative streak. Reopening uses the same opening rule and adds a period to the existing episode.
5. Mark ENDED after 72 elapsed hours without reopening and sufficient valid coverage. Proposed guard: require valid negatives across every intervening scheduled light window, no unresolved candidate and no significant monitoring gap. Until a measured gap tolerance is configured, require complete expected coverage or manual adjudication. Missing frames never count as negatives. Make thresholds configurable.
6. Recompute affected periods after correction, preserving previous revisions and flagging any remote discrepancy. Multiple flowers on one plant do not imply multiple episodes.

Example at 15-minute intervals: positive, negative, positive establishes activity at minute 30 with first sighting at minute zero. Two further negatives indicate temporary closure. A camera outage through day four requires review, never automatic completion.

## Plant Collection & Cross

[Collection project context](https://github.com/FishKepping/Plant_Collection_Webpage/blob/main/docs/PROJECT_CONTEXT.md) governs permanent identity, QR links, lifetime flowering history, breeding and lineage. Vision owns observations, review evidence, images and camera assignments. Neither application accesses the other's database.

- **0.3 read only.** Verify a versioned authenticated local REST contract for search and lookup by internal ID. Cache only required fields and show freshness. Exercise rename and offline lookup. Permit standalone operation, file exchange and explicit reconciliation of local IDs. Never guess identity or send writes from this milestone.
- **0.7 confirmed records.** Coordinate required collection-side work separately. Default to manual approval with configurable sync policy. Send source installation, stable episode ID, collection ID, revision, observed periods, timing precision, optional count, notes and review provenance. Exclude photographs. No automatic pollination entry.
- Commit edits and pending sends together. Retry transient failures with bounded backoff. Reuse the same idempotency key after lost responses. Require receiver uniqueness on source and episode, conditional revisions and persistent acknowledgements. Pause on missing mappings, authentication failures or competing edits. Collection corrections take precedence. Display the difference for review and never cascade deletions.
- Later cross assistance may show simultaneous openings and planned parent matches. Prioritisation remains open. Visibility alone cannot establish compatibility or that pollination occurred. Defer floral traits. Exclude stored pollen inventory and photo transfer.

## Home Assistant boundary

Use a dedicated integration and cards with optional Mosquitto discovery. Expose installation, environment and camera summaries only. Include monitored, open, new and pending counts, camera health, last success, storage and eventually planned opportunities. Keep individual plants inside the apps. Optional events for opening, closure, reopening, episode changes, review, opportunity and outages must not trigger unsolicited immediate notifications.

Deliver one configurable fixed-local-time daily digest in the app and through Home Assistant. Deduplicate by local date, including across restarts. Report current and earlier openings so a brief bloom is still visible. Include reviews, camera failures, storage, processing issues and eventually crossing opportunities. Configure categories individually. Default to suppressing empty days and allow text, annotated frame or plant crops. No immediate alerts by default.
