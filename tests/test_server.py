"""Unit tests for HTTP logic in src/server.py (no background server)."""

import io
import json
import unittest

from src.server import Handler


class FakeRequest:
    """Minimal request object with the attributes BaseHTTPRequestHandler uses."""

    def __init__(self, path):
        self.path = path
        self.headers = {}


class FakeHandler(Handler):
    """Override I/O so we can call do_GET directly without sockets."""

    def __init__(self, path):
        self.path = path
        self.wfile = io.BytesIO()
        self._status = None
        self._headers = []

    def send_response(self, code, message=None):
        self._status = code

    def send_header(self, key, value):
        self._headers.append((key, value))

    def end_headers(self):
        pass


class TestServer(unittest.TestCase):
    def _call(self, path):
        h = FakeHandler(path)
        h.do_GET()
        h.wfile.seek(0)
        body = h.wfile.read().decode("utf-8")
        return h._status, json.loads(body)

    def test_health(self):
        status, data = self._call("/health")
        self.assertEqual(status, 200)
        self.assertEqual(data, {"status": "ok"})

    def test_add_ok(self):
        status, data = self._call("/add?a=2&b=3")
        self.assertEqual(status, 200)
        self.assertEqual(data, {"result": 5})

    def test_add_bad_number(self):
        status, data = self._call("/add?a=abc&b=3")
        self.assertEqual(status, 400)
        self.assertIn("error", data)

    def test_add_missing_param(self):
        status, data = self._call("/add?a=2")
        self.assertEqual(status, 400)

    def test_not_found(self):
        status, data = self._call("/nope")
        self.assertEqual(status, 404)


if __name__ == "__main__":
    unittest.main()
