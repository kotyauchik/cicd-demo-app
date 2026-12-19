"""
HTTP wrapper around calculator.py using only the standard library.

Endpoints:
  GET /health          -> 200 {"status": "ok"}
  GET /add?a=2&b=3     -> 200 {"result": 5}
  Invalid numbers      -> 400 {"error": "..."}
"""

import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

from src.calculator import add


class Handler(BaseHTTPRequestHandler):
    def _send_json(self, code, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)

        if parsed.path == "/health":
            self._send_json(200, {"status": "ok"})
            return

        if parsed.path == "/add":
            qs = parse_qs(parsed.query)
            try:
                a = float(qs["a"][0])
                b = float(qs["b"][0])
            except (KeyError, IndexError, ValueError):
                self._send_json(400, {"error": "a and b must be numbers"})
                return
            result = add(a, b)
            # keep int if whole number for nicer JSON
            if result == int(result):
                result = int(result)
            self._send_json(200, {"result": result})
            return

        self._send_json(404, {"error": "not found"})

    def log_message(self, fmt, *args):
        # quieter logs
        pass


def main():
    port = int(os.environ.get("PORT", "8080"))
    server = HTTPServer(("0.0.0.0", port), Handler)
    server.serve_forever()


if __name__ == "__main__":
    main()
