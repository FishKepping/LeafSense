"""Finite ESPHome snapshot trial. Each run owns a new private directory."""

import argparse
import csv
from datetime import datetime, timedelta, timezone
from http.client import HTTPConnection, HTTPException
from io import BytesIO
from pathlib import Path
import re
import sys
import time

from PIL import Image


MAX_BYTES = 8 * 1024 * 1024
FIELDS = [
    "slot", "due_utc", "started_utc", "received_utc", "camera", "profile",
    "preview", "result", "latency_ms", "bytes", "width", "height", "file",
]


def utc_now():
    return datetime.now(timezone.utc)


def stamp(when):
    return when.isoformat(timespec="milliseconds").replace("+00:00", "Z")


class InvalidSnapshot(Exception):
    """A response that cannot be used as photographic evidence."""


def snapshot(host, port, timeout):
    """Contact the camera directly. Never follow redirects or system proxies."""
    conn = HTTPConnection(host, port, timeout=timeout)
    try:
        conn.request("GET", "/", headers={"Connection": "close"})
        response = conn.getresponse()
        if response.status != 200:
            raise InvalidSnapshot(f"http_{response.status}")
        if response.headers.get_content_type() != "image/jpeg":
            raise InvalidSnapshot("wrong_content_type")
        size = response.length
        if size is not None and size > MAX_BYTES:
            raise InvalidSnapshot("oversize")
        data = response.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise InvalidSnapshot("oversize")
        if size is not None and len(data) != size:
            raise InvalidSnapshot("short_read")
        return data
    finally:
        conn.close()


def dimensions(data):
    """Decode before recording success. Preserve the camera's original bytes."""
    if not data.startswith(b"\xff\xd8") or not data.endswith(b"\xff\xd9"):
        raise InvalidSnapshot("incomplete_jpeg")
    try:
        with Image.open(BytesIO(data), formats=["JPEG"]) as image:
            if image.width * image.height > 2560 * 1920:
                raise InvalidSnapshot("oversize_pixels")
            image.load()
            return image.size
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as exc:
        raise InvalidSnapshot("invalid_jpeg") from exc


def record(args, row):
    row["started_utc"] = stamp(utc_now())
    start = time.monotonic()
    try:
        data = snapshot(args.host, args.port, args.timeout)
        row["received_utc"] = stamp(utc_now())
        row["bytes"] = len(data)
    except InvalidSnapshot as exc:
        row["result"] = str(exc)
        return
    except (OSError, HTTPException) as exc:
        row["result"] = type(exc).__name__
        return
    finally:
        row["latency_ms"] = round(1000 * (time.monotonic() - start))

    try:
        row["width"], row["height"] = dimensions(data)
    except InvalidSnapshot as exc:
        row["result"] = str(exc)
        return

    target = args.out / f"frame-{row['slot']:04d}.jpg"
    temp = target.with_suffix(".part")
    try:
        temp.write_bytes(data)
        temp.replace(target)
    finally:
        temp.unlink(missing_ok=True)
    row.update(result="ok", file=target.name)


def run(args):
    args.out.mkdir(parents=True, exist_ok=False)
    good = 0
    with (args.out / "captures.csv").open("x", newline="", encoding="utf-8") as log:
        writer = csv.DictWriter(log, fieldnames=FIELDS)
        writer.writeheader()
        first = utc_now()
        for index in range(args.count):
            due = first + timedelta(seconds=index * args.interval)
            row = dict(slot=index + 1, due_utc=stamp(due), camera=args.camera,
                       profile=args.profile, preview=args.preview)
            # Use wall time so a sleeping laptop cannot silently extend a light cycle.
            while (remaining := (due - utc_now()).total_seconds()) > 0:
                time.sleep(min(remaining, 1))
            if -remaining >= args.interval:
                row["result"] = "missed"
            else:
                record(args, row)
            writer.writerow(row)
            log.flush()
            good += row["result"] == "ok"
            print(row["due_utc"], row["slot"], row["result"], row.get("file", ""), flush=True)

    print(f"{good}/{args.count} JPEGs saved in {args.out}")
    return 0 if good == args.count else 1


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host", help="Camera IP address or hostname, without http:// or port")
    parser.add_argument("--port", type=int, default=8081)
    parser.add_argument("--out", required=True, type=Path, help="New private directory for this run")
    parser.add_argument("--camera", default="cam1")
    parser.add_argument("--profile", required=True, help="Short ID for the recorded mount and settings")
    parser.add_argument("--preview", choices=("off", "on"), default="off",
                        help="Record whether a separate stream is open. Does not open one.")
    parser.add_argument("--count", type=int, default=1, help="Number of slots including failures")
    parser.add_argument("--interval", type=int, default=900, help="Seconds between starts")
    parser.add_argument("--timeout", type=int, default=10, help="Socket timeout in seconds")
    args = parser.parse_args(argv)
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9.-]*", args.host) or not 1 <= args.port <= 65535:
        parser.error("Use an IPv4 address or DNS name and a port from 1 to 65535")
    for label in (args.profile, args.camera):
        if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,63}", label):
            parser.error("Use short alphanumeric camera and profile IDs, optionally with . - or _")
    if min(args.count, args.interval, args.timeout) < 1:
        parser.error("Count, interval and timeout must be positive")
    try:
        return run(args)
    except FileExistsError:
        parser.error("Output already exists. Choose a fresh directory to preserve earlier evidence.")
    except OSError as exc:
        print(f"Storage error. Trial interrupted: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
