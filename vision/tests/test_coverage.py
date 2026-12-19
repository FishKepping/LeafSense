"""Exercise the field worksheet against local, synthetic capture runs."""

import csv
from io import BytesIO
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

from tools import capture, coverage


class Worksheet(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.sheet = Path(folder.name, "tray.csv")
        coverage.create(self.sheet)
        with self.sheet.open(newline="", encoding="utf-8-sig") as file:
            self.rows = list(csv.DictReader(file))

    def evidence(self, run="test-run", camera="cam1", profile="corner", size=(80, 60), failed=False):
        buf = BytesIO()
        Image.new("RGB", size, "pink").save(buf, "JPEG")
        with patch("sys.stdout"), patch.object(
                capture, "snapshot", return_value=buf.getvalue(), side_effect=TimeoutError if failed else None):
            result = capture.main(["localhost", "--out", str(self.sheet.parent / run),
                                   "--camera", camera, "--profile", profile])
        self.assertEqual(result, 1 if failed else 0)

    def review(self, index=0, **changes):
        row = self.rows[index]
        row.update(run="test-run", slot="1", axis_a_px="12.5", axis_b_px="7", glare="no",
                   obstruction="no", reviewer="private-reviewer", verdict="visible",
                   action="private-note")
        row.update(changes)
        with self.sheet.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=list(row))
            writer.writeheader()
            writer.writerows(self.rows)
        return coverage.report(self.sheet)

    def test_new_sheet_has_all_unreviewed_pairs_and_cannot_be_overwritten(self):
        self.assertEqual(len(self.rows), 66)
        self.assertEqual(len({row["position"] for row in self.rows}), 11)
        self.assertEqual(len({row["colour"] for row in self.rows}), 6)
        self.assertEqual(len({(row["position"], row["colour"]) for row in self.rows}), 66)
        report = coverage.report(self.sheet)
        self.assertIn("0/66", report)
        self.assertGreaterEqual(report.count("?"), 66)
        with self.assertRaises(FileExistsError):
            coverage.create(self.sheet)

    def test_report_shows_reviewed_targets_without_private_details(self):
        self.evidence()
        self.assertIn("1/66", self.review())
        self.review(1, verdict="marginal")
        report = self.review(2, verdict="unobservable", axis_a_px="", axis_b_px="")
        self.assertIn("3/66", report)
        self.assertIn("| near-left | V | M | U | ? | ? | ? |", report)
        for detail in ("private-reviewer", "private-note", "test-run", "frame-0001.jpg"):
            self.assertNotIn(detail, report)

    def test_failed_slot_and_missing_file_do_not_count_as_visible(self):
        self.evidence("failed", failed=True)
        with self.assertRaises(ValueError):
            self.review(run="failed")
        self.evidence()
        (self.sheet.parent / "test-run" / "frame-0001.jpg").unlink()
        with self.assertRaises(ValueError):
            self.review()

    def test_visible_requires_valid_axes_and_a_known_verdict(self):
        self.evidence()
        for field in ("axis_a_px", "axis_b_px"):
            for value in ("", "-1", "0", "inf", "nan", "101"):
                with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                    self.review(**{field: value})
        with self.assertRaises(ValueError):
            self.review(verdict="probably")
        with self.assertRaises(ValueError):
            self.review(reviewer=" ")

    def test_cannot_mix_camera_profile_or_dimensions_on_one_sheet(self):
        self.evidence()
        self.review()
        for changes in (dict(camera="cam2"), dict(profile="moved"), dict(size=(90, 60))):
            run = next(iter(changes))
            self.evidence(run, **changes)
            with self.subTest(run=run), self.assertRaises(ValueError):
                self.review(1, run=run)
