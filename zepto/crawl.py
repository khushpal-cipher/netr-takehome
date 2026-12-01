"""Part 1: Zepto search crawl (3 Bengaluru addresses x 10 keywords) -> zepto_results.csv

Honest status: on 1 Dec 2026 Zepto's CDN answered every plain HTTP request with an AWS WAF bot challenge
(HTTP 202, empty body, header x-amzn-waf-action: challenge), and robots.txt disallows /search and /api/.
This script therefore does a PREFLIGHT first and STOPS if it is challenged. It does not solve challenges, rotate IPs,
fake browsers or copy tokens. Rows it could not measure are written with in_stock and price empty and a note in the log,
never as zeros. See HALF_PAGE.md.

Run:  python zepto/crawl.py            (stdlib only)
Env:  ZEPTO_SEARCH_URL  full URL template of the search call, with {query} and {store_id}, once the real endpoint is known
"""
import csv, json, os, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
UA = "netr-takehome-research/1.0"
GAP = 4  # seconds between requests: about one every 3-5 seconds
ADDRESSES = [("Koramangala 5th Block", "560095"), ("Whitefield (ITPL Main Road)", "560066"), ("Yelahanka New Town", "560064")]
KEYWORDS = ["protein bar", "peanut butter", "greek yogurt", "cold coffee", "energy drink", "dark chocolate", "muesli", "ice cream", "chips", "paneer"]
COLUMNS = ["locality", "keyword", "position", "product", "brand", "sponsored", "price", "in stock", "units available", "store_id", "crawled_at"]


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json,text/html"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()


def challenged(status, headers, body):
    h = {k.lower(): v for k, v in headers.items()}
    return h.get("x-amzn-waf-action") == "challenge" or status in (202, 403, 429) and not body


def preflight(log):
    """One request to the public home page. Saves the raw response headers as evidence."""
    status, headers, body = get("https://www.zepto.com/")
    with open(os.path.join(HERE, "raw", "preflight_home.json"), "w") as f:
        json.dump({"crawled_at": now(), "status": status, "headers": headers, "body_bytes": len(body)}, f, indent=1)
    if challenged(status, headers, body):
        log("STOP: bot challenge (HTTP %s, x-amzn-waf-action=%s). Not attempting to get past it." % (status, headers.get("x-amzn-waf-action")))
        return False
    return True


def main():
    log_lines = []
    def log(m):
        print(m, flush=True); log_lines.append("%s %s" % (now(), m))
    out = os.path.join(HERE, "zepto_results.csv")
    with open(out, "w", newline="") as f:
        csv.writer(f).writerow(COLUMNS)
    ok = preflight(log)
    tmpl = os.environ.get("ZEPTO_SEARCH_URL")
    if ok and not tmpl:
        log("Preflight passed but ZEPTO_SEARCH_URL is not set: the real search endpoint has not been identified, so nothing is guessed.")
        ok = False
    if ok:
        with open(out, "a", newline="") as f:
            w = csv.writer(f)
            for loc, pin in ADDRESSES:
                for kw in KEYWORDS:
                    time.sleep(GAP)
                    status, headers, body = get(tmpl.format(query=urllib.parse.quote(kw), store_id=pin))
                    if challenged(status, headers, body):
                        log("STOP mid-run: challenged at %s / %s" % (loc, kw)); break
                    path = os.path.join(HERE, "raw", "%s_%s.json" % (pin, kw.replace(" ", "_")))
                    open(path, "wb").write(body)
                    log("saved raw response %s (parsing needs the real response shape, which we have not seen)" % os.path.basename(path))
    open(os.path.join(HERE, "crawl_log.txt"), "w").write("\n".join(log_lines) + "\n")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
