# LeafSense Vision 0.1 · Camera bring-up and physical coverage

**Ready for a first bench trial.** Can one corner-mounted XIAO reliably show a 30 mm open flower across the 1500 × 600 mm tray? The answer, the installed sensor and the number of cameras needed are still unknown. This kit works independently of LeafSense Thermal. The Raspberry Pi app and automatic detection come later.

Start with one original JPEG. Then [test the tray and record the evidence](field/Trial.md). Run all commands below from this directory, using Python 3.12 and a dedicated environment if available.

## 1 · Prepare the XIAO

Use a Seeed Studio **XIAO ESP32S3 Sense** with the camera expansion board, antenna, stable USB power and a USB data cable. With power disconnected, check the module seating, board markings, lens and camera ribbon. Match the [Seeed pinout and camera variants](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/) to the [single device YAML](cameras/esphome/leafsense-vision.yaml). It uses the Sense camera bus, 8 MB flash, octal PSRAM and ESP-IDF. Do not install it over a thermal node.

**Restrict the camera to a trusted network before connecting.** Allow TCP 8080 and 8081 only from the trial computer. Both [image endpoints](https://esphome.io/components/esp32_camera_web_server/) serve unauthenticated plain HTTP. API and [OTA encryption](https://esphome.io/components/ota/esphome/) protect separate connections. Keep the image ports off public, guest and forwarded networks. If you cannot isolate them, postpone the HTTP trial.

Use ESPHome **2026.12.1** for the configuration below. In Home Assistant ESPHome Device Builder, create a new device, replace its YAML with the entire linked file and add any missing keys from [secrets.yaml.example](cameras/esphome/secrets.yaml.example) to the existing secrets editor. Preserve existing entries. Use your 2.4 GHz Wi-Fi and a fresh 32-byte base64 key for `vision_api_key`. Generate the key locally with the first command below. Validate, install by USB, open serial logs and press reset to see identification.

For the CLI route, copy the example to `cameras/esphome/secrets.yaml`, fill in all three values, then validate and install. Select the XIAO USB serial port when prompted.

```sh
python -c "import base64, secrets; print(base64.b64encode(secrets.token_bytes(32)).decode())"
python -m pip install esphome==2026.12.1
esphome config cameras/esphome/leafsense-vision.yaml
esphome run cameras/esphome/leafsense-vision.yaml
```

The first command prints a private key. Keep it local. If the board already has firmware you need, save its configuration and recovery image before flashing. To roll back, reinstall that build over USB.

## 2 · Confirm the first frame

1. In the USB boot log (115200), check PSRAM and camera startup. Record the `vision` line, the physical marking and the assigned IP privately. The firmware maps PID `0x0026` to OV2640, `0x3660` to OV3660 and `0x5640` to OV5640. Investigate an unknown PID or disagreement before raising the resolution. A camera detection failure is distinct from a Wi-Fi failure.
2. From the trusted computer, replace `CAMERA_IP` with that IP. Open `http://CAMERA_IP:8081/` for a JPEG. Move a card in the scene. Open `http://CAMERA_IP:8080/` for live MJPEG and verify the view changes. Close the stream before baseline captures. Use one live viewer at a time.
3. Install the local capture tool's dependency and take a still. Use a fresh output name for each run.

```sh
python -m pip install -r requirements.txt
python tools/capture.py CAMERA_IP --profile a800 --out private/first
```

Open `private/first/frame-0001.jpg` and check `private/first/captures.csv` for actual size, time, bytes and latency. Confirm the image is current and oriented correctly with a labelled arrow. A different image size from the request is a profile discrepancy. Resolve it before comparing images. Keep private files, original JPEGs, logs and secrets out of Git.

## 3 · Tune one variable at a time

| Setting | First trial | Next comparison |
|---|---|---|
| Resolution | 800 × 600 | Set `frame_size` to `1600x1200`. Try `2048x1536` only on a confirmed compatible sensor. Check the returned size each time. |
| Exposure | Auto, compensation 0 | Compare −1, 0 and +1 in the same light. Check cream and white detail. |
| Orientation | Flip and mirror off | Set `flip` and `mirror` using the arrow. Record physical rotation separately. |
| JPEG | Quality 10, up to 2 fps | Compare size, latency and fine detail before changing `quality`. Lower values increase quality. |

Edit the substitutions in the YAML and reinstall to change the boot settings. The optional encrypted ESPHome API exposes exposure compensation (−2 to +2), Wi-Fi signal, uptime, ESPHome version and restart. Live compensation resets to the configured value on reboot. Verify its effect in a fresh still. The API can remain disconnected throughout the trial. See [ESPHome camera settings](https://esphome.io/components/esp32_camera/).

If the camera fails to initialise, check the ribbon and PSRAM log with the baseline settings. If Wi-Fi is missing, verify the antenna, 2.4 GHz network and credentials. If a snapshot stalls, close other viewers, check power and retry a new run at 800 × 600. Record failures, including any fallback settings.

## 4 · Run the field test

Use the [trial sheet](field/Trial.md), [printable targets](tools/targets.html) and [offline ruler](tools/measure.html). Open the HTML files locally in a browser. Keep the originals at their native resolution.

The [capture diagnostic](tools/capture.py) makes one request per due slot, beginning immediately. It saves only decodable JPEGs, unchanged, by temporary file and rename. The log records UTC host times, requested profile ID, observed dimensions, transfer latency, bytes and errors. Receipt time is a proxy for exposure time. `--preview on` labels an independently opened stream. `--timeout` is the socket timeout in seconds. Exit codes are 0 for all saved, 1 for any missed or failed slot and 2 for invalid use or a storage error. No retries or backfill. If interrupted, preserve the partial run and restart in a fresh directory.

## Developer checks

```sh
python -m unittest discover -s tests -v
esphome config cameras/esphome/leafsense-vision.yaml
esphome compile cameras/esphome/leafsense-vision.yaml
```

The repository's Vision camera workflow uses Python 3.12, synthetic images, a loopback server, dummy network settings and a temporary key. [The ESPHome 2026.12.1 build passed on Linux](https://github.com/FishKepping/LeafSense/actions/runs/50448964030). This build check never flashes a board. Physical coverage, sensor identity, lens focus, Wi-Fi recovery and live-view compatibility require the real installation.
