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
    return h.get("x-amzn-waf-action") == "challenge" or (status in (202, 403) and not body)   # a bare 429 is a rate limit, not a challenge


def preflight(log):
    """One request to the public home page. Saves the raw response headers as evidence."""
    status, headers, body = get("https://www.zepto.com/")
    with open(os.path.join(HERE, "raw", "preflight_home.json"), "w") as f:
        json.dump({"crawled_at": now(), "status": status, "headers": headers, "body_bytes": len(body)}, f, indent=1)
    if challenged(status, headers, body):
        log("STOP: bot challenge (HTTP %s, x-amzn-waf-action=%s). Not attempting to get past it." % (status, headers.get("x-amzn-waf-action")))
        return False
    return True


class Challenged(Exception):
    pass


def fetch(url, sleep=time.sleep, tries=4, get_fn=None):
    """GET with the retry rules we would use daily: wait for Retry-After on 429, back off on 5xx/timeouts, stop dead on a challenge."""
    get_fn = get_fn or get
    for attempt in range(tries):
        try:
            status, headers, body = get_fn(url)
        except (urllib.error.URLError, TimeoutError, OSError):
            sleep(min(30, 2 * (attempt + 1))); continue
        if challenged(status, headers, body):
            raise Challenged("HTTP %s, x-amzn-waf-action=%s" % (status, {k.lower(): v for k, v in headers.items()}.get("x-amzn-waf-action")))
        if status == 429 or status >= 500:
            try:
                wait = float({k.lower(): v for k, v in headers.items()}.get("retry-after", 0))
            except ValueError:
                wait = 0
            sleep(min(60, max(wait, 2 * (attempt + 1)))); continue
        return status, headers, body
    return None, {}, b""


def write_csv_rows(path, rows, header=False):
    """Unknown values are blank, never 0 or 'no'."""
    with open(path, "w" if header else "a", newline="") as f:
        w = csv.writer(f)
        if header:
            w.writerow(COLUMNS)
        for r in rows:
            w.writerow(["" if r.get(c) is None else r.get(c) for c in COLUMNS])


def done_searches(path):
    if not os.path.exists(path):
        return set()
    with open(path, newline="") as f:
        return {(r["locality"], r["keyword"]) for r in csv.DictReader(f)}


def crawl(tmpl, out, parse, searches=None, gap=GAP, sleep=time.sleep, max_searches=None, log=print, get_fn=None):
    """Generic crawl loop (used by the test fixture; the real run has no parser). `parse(body) -> (store_id, [item dicts])` is injected: the real response shape is unknown to us, so the
    real run passes no parser and only saves raw responses. A search whose response names another store is NOT written.
    Searches already in the CSV are skipped, so a stopped run resumes. `searches` is a list of (locality, store_id, keyword); the store id asked for must come back in the response. Returns (status, stats)."""
    real_out = os.path.join(HERE, "zepto_results.csv")
    host = urllib.parse.urlparse(tmpl).hostname or ""
    if host in ("localhost", "127.0.0.1", "::1") and os.path.abspath(out) == os.path.abspath(real_out):
        raise SystemExit("Refusing to write test-server output to the real Part 1 CSV. Give a different output path.")
    if not os.path.exists(out):
        write_csv_rows(out, [], header=True)
    done, stats, n = done_searches(out), {"measured": 0, "zero": 0, "not_measured": 0, "skipped": 0}, 0
    plan = searches if searches is not None else [(loc, pin, kw) for loc, pin in ADDRESSES for kw in KEYWORDS]
    for loc, pin, kw in plan:
        if (loc, kw) in done:
            stats["skipped"] += 1; continue
        if max_searches is not None and n >= max_searches:
            return "stopped", stats
        n += 1
        sleep(gap)
        try:
            status, headers, body = fetch(tmpl.format(query=urllib.parse.quote(kw), store_id=pin), sleep=sleep, get_fn=get_fn)
        except Challenged as e:
            log("STOP: bot challenge (%s). Not attempting to get past it." % e)
            return "challenged", stats
        if status != 200 or parse is None:
            stats["not_measured"] += 1; log("not measured: %s / %s (status %s)" % (loc, kw, status)); continue
        try:
            store_id, items = parse(body)
        except Exception as e:
            stats["not_measured"] += 1; log("not measured: %s / %s (unparseable: %s)" % (loc, kw, type(e).__name__)); continue
        if not store_id or store_id != pin:
            stats["not_measured"] += 1; log("not measured: %s / %s (response is for store %s, not the one asked for)" % (loc, kw, store_id)); continue
        if not items:
            stats["zero"] += 1; log("real zero results: %s / %s" % (loc, kw)); continue
        ts = now()
        rows = [dict(it, locality=loc, keyword=kw, position=i + 1, store_id=store_id, crawled_at=ts) for i, it in enumerate(items)]
        write_csv_rows(out, rows); stats["measured"] += 1
    return "done", stats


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
