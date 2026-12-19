# Detection and release validation

## Build a baseline before training

In 0.4 collect manually verified positive and negative images without requiring a detector. In 0.5 use OpenCV and NumPy to check exposure, focus, movement and visibility before evaluating each masked crop. Compare a reviewed non-flowering reference at similar lighting with current colour, difference area, contour, shape and texture. Store component scores and detector version. Freeze reference updates during candidate or active periods. Rebuild references after reassignment or camera movement. A score is not a calibrated probability.

Compare colour alone, change alone and combined evidence on identical held-out data. Apply [temporal rules](Observations.md) separately. Review all initial positives and sample negatives across positions and times. Allow configurable review later. Include missed flowers found independently by a grower to measure recall. Retain the original prediction separately from the corrected label.

## Dataset and models

Filter and batch label by plant, date, species, colour, position and result. Include open, no open, bud, closed, spent, obstructed, poor quality, empty, uncertain and difficult negatives. Treat ambiguous samples as review cases. Track exclusions and representation gaps. Preserve original geometry, label revision, capture group and provenance.

Export images, annotations, ROI revisions, metadata, checksums, a versioned manifest and README. Offer pseudonymous IDs and strip sensitive metadata before external sharing. Keep private data outside Git. Group adjacent frames, all views of one episode and related crops together. Hold out independent plants and dates, report overlap and avoid tuning on the test split.

In 0.8 train a small ROI classifier on the user's desktop with portable scripts. Start with PyTorch and ONNX, benchmark available CPU runtimes on the Pi 5 and retain interchangeable backends. Record seed, split, preprocessing, dependencies, model checksum and metrics. Compare against the fixed baseline and hybrid approach. Require manual training and deployment approval. Restore the previous model and preprocessing if health or accuracy regresses. Defer acceleration, automated training, isolated replay and non-writing shadow evaluation.

## Gates

| Measure | Prototype 0.5 | Stable 1.0 |
|---|---:|---:|
| Episode recall | ≥85% | ≥95% |
| Episode precision | ≥85% | ≥95% |
| Opening detection delay during valid monitoring | ≤60 min | ≤30 min |
| Successful scheduled captures | ≥95% | ≥99% |
| Duplicate confirmed collection records once sync exists | 0 | 0 |

Match one prediction to at most one reviewed episode on the same plant with overlapping opening evidence. Count extra predictions as false positives. Recall divides matches by true episodes, precision by reported episodes. Report raw counts, uncertainty, image-level results and breakdowns by view, distance, species and colour. Zero denominators mean insufficient evidence. Report coverage exclusions and missed plants explicitly. A small or unrepresentative sample cannot establish a release claim.

Measure delay from independently observed opening to automatic confirmation, separate from first sighting and digest delivery. Report maximum, distribution and breaches. At 15-minute intervals two positives may take 30 minutes from opening. A missed vote can exceed that target. Evaluate cadence and evidence rules against measured delays. Count unique successful scheduled slots over all due slots including outages, excluding planned off periods. At release verify every assigned plant has an adequate view.

## Failure tests

| Exercise | Required evidence |
|---|---|
| Freeze, edit and reload masks on touch and desktop | Same source pixels selected across zoom, resize and restart |
| Move plant between two captures during processing | Old frame resolves to prior identity, new frame to current assignment |
| Two cameras see one bloom | One vote per slot, one episode, conflicts routed for review |
| Darkness, outage, reopening and 72-hour boundary | No false closure from missing data, periods retained across restart |
| Collection down, lost acknowledgement, remote edit | Durable queue, one remote record, visible conflict |
| Disk pressure, interrupted write, schema upgrade and restore | Protected images intact, recoverable database and no duplicate sends |
| Clean install, upgrade, Wi-Fi loss and sustained live view | Measure Pi memory, CPU, storage writes, latency and missed slots |
| Offline operation and notification retries | Local UI works, one fixed-time digest, zero per-plant HA entities |

Archive test configuration and redacted results with release notes. Hardware commissioning and all performance measurements remain outstanding.
