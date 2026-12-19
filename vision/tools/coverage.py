"""Prepare a private target worksheet or print its redacted human review map."""

import argparse
import csv
from itertools import product
import math
from pathlib import Path
import re

from PIL import Image


POSITIONS = [f"{depth}-{side}" for depth in ("near", "middle", "far")
             for side in ("left", "centre", "right")] + ["below-lens", "behind-tall-plant"]
COLOURS = ("yellow", "cream", "white", "pink", "red", "orange")
FIELDS = ("position", "colour", "run", "slot", "x_mm", "y_mm", "axis_a_px",
          "axis_b_px", "glare", "obstruction", "reviewer", "verdict", "action")
CODES = {"visible": "V", "marginal": "M", "unobservable": "U"}


def create(sheet):
    sheet.parent.mkdir(exist_ok=True, parents=True)
    with sheet.open("x", newline="", encoding="utf-8") as out:
        writer = csv.writer(out)
        writer.writerow(FIELDS)
        for position, colour in product(POSITIONS, COLOURS):
            writer.writerow([position, colour] + [""] * (len(FIELDS) - 2))


def evidence(folder, row):
    """Join a review to one successful slot and its unchanged-size original."""
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", row["run"]):
        raise ValueError("Use the short run directory name")
    run = folder / row["run"]
    with (run / "captures.csv").open(encoding="utf-8-sig", newline="") as log:
        matches = [s for s in csv.DictReader(log) if s["slot"] == row["slot"]]
    if len(matches) != 1 or matches[0]["result"] != "ok":
        raise ValueError("Select a unique successful capture")
    frame = matches[0]
    if not frame["received_utc"] or not re.fullmatch(r"frame-[0-9]+\.jpg", frame["file"]):
        raise ValueError("Missing capture time or invalid frame reference")
    path = run / frame["file"]
    with Image.open(path, formats=["JPEG"]) as photo:
        if (photo.size != (int(frame["width"]), int(frame["height"]))
                or path.stat().st_size != int(frame["bytes"])):
            raise ValueError("JPEG size differs from the log")
        photo.load()
        return frame["camera"], frame["profile"], photo.size


def report(sheet):
    marks = {}
    profiles = set()
    seen = set()
    with sheet.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if not reader.fieldnames or sorted(reader.fieldnames) != sorted(FIELDS):
            raise ValueError("Restore the original worksheet header")
        for row in reader:
            try:
                key = row["position"], row["colour"]
                if key in seen or key[0] not in POSITIONS or key[1] not in COLOURS:
                    raise ValueError("Duplicate or unknown position and colour")
                seen.add(key)
                if not row["verdict"]:
                    continue
                if row["verdict"] not in CODES or not row["reviewer"].strip():
                    raise ValueError("Use a known verdict and identify the reviewer")
                camera, profile, size = evidence(sheet.parent, row)
                profiles.add((camera, profile, size))
                if len(profiles) > 1:
                    raise ValueError("Use a separate sheet per camera, profile and resolution")
                for axis in ("axis_a_px", "axis_b_px"):
                    if row[axis] or row["verdict"] == "visible":
                        length = float(row[axis])
                        if not math.isfinite(length) or not 0 < length <= math.hypot(*size):
                            raise ValueError("Invalid measured axis")
                marks[key] = CODES[row["verdict"]]
            except (KeyError, OSError, ValueError, TypeError, AttributeError) as exc:
                raise ValueError(f"Worksheet row {reader.line_num}: {exc}") from exc

    total = len(POSITIONS) * len(COLOURS)
    lines = [f"30 mm targets reviewed: {len(marks)}/{total}", "",
             "V visible / M marginal / U unobservable / ? unreviewed", "",
             "| Position | " + " | ".join(COLOURS) + " |", "|---|" + "---|" * len(COLOURS)]
    for position in POSITIONS:
        cells = [marks.get((position, colour), "?") for colour in COLOURS]
        lines.append(f"| {position} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sheet", type=Path)
    parser.add_argument("--new", action="store_true", help="Create a blank worksheet")
    args = parser.parse_args()
    try:
        if args.new:
            create(args.sheet)
        else:
            print(report(args.sheet))
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
