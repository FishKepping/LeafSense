"""Run from vision/ with python -m unittest discover -s tests."""

import csv
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from io import BytesIO
from pathlib import Path
import tempfile
from threading import Thread
import unittest
from unittest.mock import patch

from PIL import Image

from tools import capture


def jpeg():
    buf = BytesIO()
    Image.new("RGB", (80, 60), "orange").save(buf, "JPEG")
    return buf.getvalue()


class Camera(BaseHTTPRequestHandler):
    def do_GET(self):
        self.server.requests.append(self.path)
        status, kind, body, length = self.server.replies.pop(0)
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(length))
        if status == 302:
            self.send_header("Location", "/elsewhere")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


class Trial(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.out = Path(folder.name, "trial")
        self.args = ["127.0.0.1", "--out", str(self.out), "--profile", "corner-a",
                     "--preview", "on", "--interval", "1"]

    def rows(self):
        with (self.out / "captures.csv").open(newline="", encoding="utf-8") as log:
            return list(csv.DictReader(log))

    def test_http_failure_then_recovery_preserves_original(self):
        data = jpeg()
        with HTTPServer(("127.0.0.1", 0), Camera) as server:
            server.requests = []
            server.replies = [(503, "text/plain", b"", 0),
                              (200, "image/jpeg", data, len(data))]
            worker = Thread(target=server.serve_forever, args=(0.05,), daemon=True)
            worker.start()
            try:
                result = capture.main(self.args + ["--port", str(server.server_port), "--count", "2"])
            finally:
                server.shutdown()
                worker.join()
        self.assertEqual(server.requests, ["/", "/"])
        self.assertEqual(result, 1)
        failed, ok = self.rows()
        self.assertEqual((failed["result"], failed["file"]), ("http_503", ""))
        self.assertEqual((ok["slot"], ok["preview"], ok["profile"]), ("2", "on", "corner-a"))
        self.assertEqual((ok["width"], ok["height"], ok["bytes"]), ("80", "60", str(len(data))))
        self.assertTrue(ok["received_utc"].endswith("Z"))
        self.assertEqual((self.out / ok["file"]).read_bytes(), data)
        self.assertEqual(len(list(self.out.glob("*.jpg"))), 1)

    def test_bad_http_responses_never_follow_redirects_or_save_images(self):
        with HTTPServer(("127.0.0.1", 0), Camera) as server:
            server.requests = []
            server.replies = [
                (302, "text/html", b"", 0),
                (200, "multipart/x-mixed-replace", b"", 0),
                (200, "image/jpeg", b"", capture.MAX_BYTES + 1),
                (200, "image/jpeg", b"short", 20),
            ]
            worker = Thread(target=server.serve_forever, args=(0.05,), daemon=True)
            worker.start()
            try:
                for reason in ["http_302", "wrong_content_type", "oversize", "short_read"]:
                    with self.assertRaisesRegex(capture.InvalidSnapshot, reason):
                        capture.snapshot("127.0.0.1", server.server_port, 2)
            finally:
                server.shutdown()
                worker.join()
            self.assertEqual(server.requests, ["/"] * 4)

    def test_bad_jpeg_is_a_failed_slot(self):
        for body in [jpeg()[:-2], b"\xff\xd8bad\xff\xd9", b"html"]:
            with self.assertRaises(capture.InvalidSnapshot):
                capture.dimensions(body)
        with patch.object(capture, "snapshot", return_value=jpeg()[:-2]):
            self.assertEqual(capture.main(self.args), 1)
        self.assertEqual(self.rows()[0]["result"], "incomplete_jpeg")
        self.assertFalse(list(self.out.glob("*.jpg")))

    def test_missed_slots_are_not_replayed(self):
        start = datetime(2026, 1, 1, tzinfo=timezone.utc)
        clock = [start]

        def delayed(*args):
            clock[0] = start + timedelta(seconds=3.1)
            return jpeg()

        with patch.object(capture, "utc_now", side_effect=lambda: clock[0]), \
                patch.object(capture, "snapshot", side_effect=delayed) as camera:
            self.assertEqual(capture.main(self.args + ["--count", "4"]), 1)
        self.assertEqual(camera.call_count, 2)
        self.assertEqual([r["result"] for r in self.rows()], ["ok", "missed", "missed", "ok"])
        self.assertEqual(len({r["due_utc"] for r in self.rows()}), 4)

    def test_timeout_logged_without_private_details(self):
        with patch.object(capture, "snapshot", side_effect=TimeoutError("private endpoint")):
            self.assertEqual(capture.main(self.args), 1)
        self.assertEqual(self.rows()[0]["result"], "TimeoutError")
        self.assertNotIn("private endpoint", (self.out / "captures.csv").read_text())

    def test_success_and_overwrite_protection(self):
        with patch.object(capture, "snapshot", return_value=jpeg()) as camera:
            self.assertEqual(capture.main(self.args), 0)
            with self.assertRaises(SystemExit), patch("sys.stderr"):
                capture.main(self.args)
            camera.assert_called_once()
        self.assertEqual(len(self.rows()), 1)

    def test_bad_arguments_never_start_a_run(self):
        for options in [["--count", "0"], ["--timeout", "-1"], ["--interval", "0"],
                        ["--profile", "=formula"], ["--port", "99999"]]:
            with self.assertRaises(SystemExit), patch("sys.stderr"):
                capture.main(self.args + options)
        self.assertFalse(self.out.exists())

    def test_failed_save_leaves_no_partial_jpeg(self):
        with patch.object(capture, "snapshot", return_value=jpeg()), \
                patch.object(Path, "replace", side_effect=OSError("disk full")), patch("sys.stderr"):
            self.assertEqual(capture.main(self.args), 2)
        self.assertEqual(self.rows(), [])
        self.assertFalse(list(self.out.glob("*.jpg")))
        self.assertFalse(list(self.out.glob("*.part")))
