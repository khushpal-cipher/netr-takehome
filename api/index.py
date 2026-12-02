"""Vercel entry point for the Peakfuel page and ask-box (demo deploy).

Serves the same page as `python -m peakfuel.web`, from a read-only copy of a crawled
database (deploy/1-peakfuel_demo.db, raw page bodies removed to keep it small).
No model key is set here, so the ask-box runs in its offline rule-based mode and says so.
"""
import json, os, shutil, sys
from http.server import BaseHTTPRequestHandler

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from peakfuel import web, ask  # noqa: E402

DB = "/tmp/peakfuel_demo.db"
if not os.path.exists(DB):
    shutil.copy(os.path.join(ROOT, "deploy", "1-peakfuel_demo.db"), DB)
_con, _d = web.build(DB)


class handler(BaseHTTPRequestHandler):
    def _reply(self, code, body, ctype):
        b = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        self._reply(200, web.page(_d), "text/html; charset=utf-8")

    def do_POST(self):
        q = self.rfile.read(int(self.headers.get("Content-Length", 0))).decode()
        self._reply(200, json.dumps(web.answer_view(q, DB)), "application/json")
