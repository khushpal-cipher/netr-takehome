"""FIXTURE_NOT_ZEPTO. A tiny local test server with an INVENTED response format. It is not Zepto, does not copy Zepto's
endpoints or JSON, and its output is never Zepto data. It exists only to exercise the crawler's failure handling and CSV writer.
Endpoints are /fixture/... ; every JSON body carries "fixture": true. Modes are chosen by the keyword in the query:
  challenge  -> HTTP 202, header x-amzn-waf-action: challenge, empty body (the response shape we actually observed from the real site)
  rate       -> first call 429 with Retry-After: 2, then 200
  wrongstore -> 200 but the body names a different store id
  empty      -> 200 with zero items (a real zero)
  anything else -> 200 with 3 products, units_available null
"""
import json, sys, time
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

SEEN = {}


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body=b"", headers=None):
        self.send_response(code)
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u = urlparse(self.path)
        if not u.path.startswith("/fixture/search"):
            return self.send(404)
        q = parse_qs(u.query)
        kw, store = q.get("q", [""])[0], q.get("store", [""])[0]
        SEEN[kw] = SEEN.get(kw, 0) + 1
        if kw == "challenge":
            return self.send(202, b"", {"x-amzn-waf-action": "challenge"})
        if kw == "rate" and SEEN[kw] == 1:
            return self.send(429, b"", {"Retry-After": "2"})
        sid = "FX-OTHER" if kw == "wrongstore" else store
        items = [] if kw == "empty" else [
            {"name": "FIXTURE %s %s" % (kw, c), "brand": "FIXTURE brand", "sponsored": c == "A", "price": 100 + i, "in_stock": i != 2, "units_available": None}
            for i, c in enumerate("ABC")]
        body = json.dumps({"fixture": True, "source": "fixture", "store_id": sid, "items": items}).encode()
        self.send(200, body, {"Content-Type": "application/json"})


def serve(port=0):
    srv = HTTPServer(("127.0.0.1", port), H)
    return srv


if __name__ == "__main__":
    print("FIXTURE_NOT_ZEPTO test server, not Zepto")
    serve(int(sys.argv[1]) if len(sys.argv) > 1 else 8792).serve_forever()
