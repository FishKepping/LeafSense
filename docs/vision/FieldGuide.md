# Camera commissioning and plant setup

The first experiment is whether a 30 mm open flower is recognisable across the tent. Keep a coverage map before choosing a detector or buying more cameras.

## Vision 0.1 field test

Use the [commissioning kit](../../vision/README.md) and keep a private [trial record](../../vision/field/Trial.md) for each setup.

1. Record the actual Seeed Studio XIAO ESP32S3 Sense board and sensor markings, firmware version, lens, orientation and available controls. Verify the matching pin map before configuration. Use permanent USB power and 2.4 GHz Wi-Fi. Start with [ESPHome snapshot and stream modes](https://esphome.io/components/esp32_camera_web_server/). Document measured failures before changing firmware.
2. Mount one camera on a rigid adjustable corner bracket looking across the 1500 × 600 mm tray. Measure actual height above crowns (roughly 300 mm clearance). Record light fixture obstruction and blind areas below the lens. Photograph the layout of about 50 plants, 30–90 mm across in 70 or 90 mm square pots.
3. Under the timed white full-spectrum LEDs capture native JPEGs at several exposures, orientations and supported resolutions. Check focus, colour, blur, clipped whites and reflections near light transitions and mid-cycle. Log bytes, capture latency and failures with and without live view.
4. Place horizontal 30 mm yellow, cream, white, pink, red and orange targets at crown height near, middle, far and both edges. Include the near blind corner and behind taller neighbours. Measure both projected axes in original pixels. A tray-plane correction cannot recover detail lost through foreshortening or occlusion. Repeat with actual flowers including contrasting throats before claiming detection performance.
5. For each position retain a private evidence frame and record camera/profile, timestamp, position, target, pixel axes, glare, obstruction, reviewer verdict and corrective action. Use visible, marginal or unobservable. Test against white cactus markings, mineral gravel, black pots, coloured labels, reflective walls and unrelated flowers.
6. Run a full light cycle, interrupt Wi-Fi, reboot the camera and test recovery during viewing. Check scheduled captures resume without duplicates. Publish a redacted coverage table and recovery results. Reposition first, then evaluate opposing or split views if needed. Count unresolved plants explicitly.

## Vision 0.3 setup wizard

Connect and preview, freeze a frame, set orientation and supported image controls, enter tray dimensions, mark corners and inspect a perspective preview. Overlay the coverage map and verify minimum target visibility. Warn on marginal views, permit manual observations and suppress negative inference from unusable views. Revalidate after camera movement or a crop change.

Suggest plant or pot regions from boundaries, colour, texture or an adjustable perspective grid. Require user review before saving. Support rectangles, circles, polygons, freehand outlines, exclusion masks, vertex edits, copy, zoom and pan. Preview the actual crop and exclusions. Save geometry against the original oriented image with a revision and camera profile. Never overwrite assignments with suggestions.

Search collection records or enter a local reference manually. Drag a plant to move it, or mark a region empty. Confirm before replacing an occupant. Close the old assignment and start the new one atomically. Allow one primary and secondary views. Pause inference during maintenance. Movement warnings and overhead QR suggestions are future work. Optional mobile QR scanning in 0.7 always allows manual fallback.

## Daily use

Build a responsive React and TypeScript interface with a canvas editor, touch gestures and keyboard alternatives. Use a collapsible navigation menu, system/light/dark themes, text and icons alongside colour, contextual help and basic/advanced settings. Test desktop, laptop, tablet and phone. Keep familiar collection and thermal controls. Configurable widgets can wait.

- Overview shows latest image, camera health, flowering plants and pending reviews. Use green for confirmed, amber for review, blue selection, white for no open flower, red for faults and grey for inactive.
- Default to latest still with live view on request. Allow periodic refresh or continuous preview where supported. Relay one upstream stream, prioritise scheduled stills and stop idle streams. Never archive live frames by default.
- Review shows reference, current and neighbouring frames. Confirm, reject, correct, flag wrong plant or mark uncertain. Add missed openings, approximate times, counts, photos and notes manually.
- History offers a calendar and filters by plant, date, species and camera. Dataset, integration, storage, backup and health screens expose pending work and recovery actions.
