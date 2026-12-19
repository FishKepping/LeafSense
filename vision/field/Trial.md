# Does one camera cover the tray?

Start after [first light](../README.md). Keep a private copy of this sheet for each mount. Run commands from the `vision` directory. Replace `CAMERA_IP` with the address from the serial log. Record actual observations in the blank fields.

## Mount and profile

| Record | Trial value |
|---|---|
| Camera ID, profile ID, date and reviewer | |
| XIAO revision, camera marking, logged PID, lens and focus | |
| ESPHome version, firmware revision, USB supply, Wi-Fi signal | |
| Requested and returned dimensions, JPEG quality, exposure, white balance | |
| Mirror, flip, bracket rotation, tilt and aim point | |
| Tray length × width, plant count, pot sizes, crown heights | |
| Lens coordinates above tray, clearance over crowns, LED obstruction | |
| Light schedule, time zone, layout JPEG and reference marker | |

1. Mount the camera on a rigid adjustable corner bracket looking down the 1500 mm length of the 600 mm wide tray. Measure the available height above crowns (about 300 mm expected). Keep the light path clear and check below the lens. Mark the bracket so movement is evident.
2. Facing down the tray from the near end, use the near-left corner as the origin. Measure **x** along the length, **y** across to the right. Photograph the full layout with the four corners labelled. Record every occupied pot by position, including any outside the frame. For roughly 50 plants, inspect small crowns, tall neighbours and pots along both walls individually.
3. Try the [settings comparisons](../README.md#3--tune-one-variable-at-a-time). Choose a new profile ID after changing mount, crop, orientation, resolution or exposure. Log control settings and test that changes take effect. Keep a frame with no targets for comparison.

## Map the minimum visible target

Print [targets.html](../tools/targets.html) at actual size on matte white A4. Check the 100 mm ruler and both diameters after cutting. Rotate the four copies between positions, or print three sheets to place one colour at all 11 positions at once. Paper colours are approximate.

```sh
python tools/coverage.py --new private/a800-mid.csv
python tools/capture.py CAMERA_IP --profile a800 --out private/mid01
```

- Sample the near, middle and far rows at the left edge, centre and right edge. Add the spot directly below the lens and a crown obscured by a taller neighbour. Record the actual x and y in mm. Keep each 30 mm disc horizontal at that plant's crown height. Rotate yellow, cream, white, pink, red and orange through every position.
- After each move, allow exposure to settle. Take another still in a new directory (`mid02`, `mid03`, …). Confirm the new arrangement in the saved JPEG. Multiple targets can reference one frame. Include difficult backgrounds such as white cactus markings, gravel, dark pots, coloured labels, reflective walls and unrelated flowers.
- Open the original JPEG in [measure.html](../tools/measure.html). Zoom in. Click opposite edges of the longest diameter and then of the shortest. Measure in source pixels. A visibly flattened target can lose most of its short axis. Avoid measuring a perspective-corrected image.
- Open the worksheet as UTF-8 comma-separated text in a spreadsheet editor. Keep the header and save as CSV. Enter the directory name alone in `run` (e.g. `mid01`) and the integer `slot` from its `captures.csv` (e.g. `1`). Together they link to the original, camera, profile, UTC time and observed resolution. Fill both axes when measurable, glare, obstruction, reviewer, verdict and corrective action. Record `none` where appropriate. Leave untested verdicts empty.
- Repeat on separate sheets near lights-on, at mid-cycle and before lights-off. Inspect focus, motion blur, clipping, colour and glare. Repeat with actual flowers and contrasting throats, recording those comparisons separately. Paper discs alone cannot establish detection accuracy.

| Verdict | Review rule |
|---|---|
| visible | The target is clearly distinguishable and both edges of each axis can be located. |
| marginal | Glare, blur, flattening or partial cover makes recognition uncertain. Measure only defensible axes. |
| unobservable | The placed target is outside the frame, hidden or indistinguishable. Retain the successful scene JPEG and note the placement. |
| blank | No review or no usable frame. A failed request supplies no visibility evidence. |

```sh
python tools/coverage.py private/a800-mid.csv
```

The command prints a redacted Markdown map. Each mark requires a reviewer and a successful slot with a matching JPEG size. It rejects mixed cameras, profiles or dimensions. `?` means unknown. The 66 cells are test cases. Count covered plants separately. Only the operator can verify target placement and judge recognisability.

## Stability and recovery

Use fresh run directories. These examples compare ten stills in each viewing condition and sample a 12-hour light period. Adjust the last count for your actual cycle. Slot 1 is immediate. Include a slot at the end if testing the lights-off transition.

```sh
python tools/capture.py CAMERA_IP --profile a800 --out private/quiet --count 10 --interval 15
# Open the stream now, then run the next command.
python tools/capture.py CAMERA_IP --profile a800 --out private/view --count 10 --interval 15 --preview on
# Close it before the long run.
python tools/capture.py CAMERA_IP --profile a800 --out private/day --count 49 --interval 900
```

Keep the computer awake and check free space first. For each recovery exercise, start a separate short-interval run long enough to span the disruption. Interrupt just the camera's Wi-Fi, restore it and note the next fresh frame. Reboot the camera with live view open. Record whether the viewer needed reopening. Move a marker to rule out a frozen scene. Compare log rows and images against planned slots, counting missed slots, failed frames, duplicates and trailing gaps. A matching scene alone does not prove a duplicate.

| Trial | Due / good | Failed / missed / duplicate | Mean bytes / latency, max latency | Event UTC → first fresh JPEG UTC | Action needed |
|---|---|---|---|---|---|
| Still only | | | | | |
| Live view open | | | | | |
| Complete light cycle | | | | | |
| Wi-Fi interrupted | | | | | |
| Reboot during live view | | | | | |

## Decision record

- **Evidence** — Attach redacted maps by profile and light phase, recovery totals, repeatability and unresolved conditions. Keep originals and identifiable logs private.
- **Actual positions** — Total occupied ___, reliably visible ___, marginal ___, unobservable ___, untested ___. Count each plant once. Unresolved = marginal + unobservable + untested. Describe the blind areas and list affected pot positions privately.
- **Next placement** — Reposition the first camera and retest affected and previously good positions. If gaps persist, compare opposing or split views. Count distinct unresolved plants again after combining verified views.
- **Conclusion** — Pending / one camera demonstrated for the stated area / additional view needed. State the limits and the evidence for the choice. Leave the conclusion pending if the evidence is incomplete. Revalidate after moving the camera or changing the crop.
