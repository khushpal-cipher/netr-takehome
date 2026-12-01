"""Resumable crawler.

Resume model: all state lives in SQLite. A page is written in ONE transaction (page row + its result rows),
so `kill -9` at any moment leaves only whole pages. On start we list every (store, keyword, day) search that
is not 'complete' and continue each from its next missing page. Nothing is kept in memory between runs.
"""
import argparse, json, sqlite3, sys, threading, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

from . import db

PAGE_SIZE = 8
DAYS = ["2026-11-%02d" % d for d in range(1, 15)]
TIMEOUT = 5          # the mock has 8 second stalls; do not wait for them
MAX_TRIES = 6        # per page, per run
MAX_ATTEMPTS = 18    # per search, across runs, before we stop retrying without --retry-failed


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class Limiter:
    """Client-side limit (the server allows about 12/s). Also pauses everyone after a 429."""
    def __init__(self, rate):
        self.gap, self.next, self.lock = 1.0 / rate, 0.0, threading.Lock()

    def wait(self):
        with self.lock:
            t = time.monotonic()
            self.next = max(self.next, t)
            sleep = self.next - t
            self.next += self.gap
        if sleep > 0:
            time.sleep(sleep)

    def pause(self, secs):
        with self.lock:
            self.next = max(self.next, time.monotonic()) + secs


class BadResponse(Exception):
    pass


def validate(body, store, kw, day, page):
    """A response is valid only if it proves it is the page we asked for. Anything else is retried, never stored."""
    if not isinstance(body, dict) or not isinstance(body.get("total"), int):
        raise BadResponse("missing total (quiet failure)")
    if body.get("store_id") != store:
        raise BadResponse("store mismatch: asked %s got %s" % (store, body.get("store_id")))
    if body.get("keyword") != kw or body.get("day") != day or body.get("page") != page:
        raise BadResponse("keyword/day/page mismatch")
    total, res = body["total"], body.get("results")
    if not isinstance(res, list):
        raise BadResponse("results not a list")
    want = max(0, min(PAGE_SIZE, total - (page - 1) * PAGE_SIZE))
    if len(res) != want:
        raise BadResponse("expected %d results on page %d (total %d), got %d" % (want, page, total, len(res)))
    for i, r in enumerate(res):
        if not isinstance(r, dict):
            raise BadResponse("result is not an object")
        if r.get("position") != (page - 1) * PAGE_SIZE + i + 1:
            raise BadResponse("unexpected position")
        for field in ("product_id", "title", "brand", "price", "mrp", "sponsored"):
            if field not in r:
                raise BadResponse("result missing field " + field)
    if bool(body.get("has_next")) != (page * PAGE_SIZE < total):
        raise BadResponse("has_next disagrees with total")


class Crawler:
    def __init__(self, base, dbpath, rate=8.0, log=print):
        self.base, self.dbpath, self.log = base.rstrip("/"), dbpath, log
        self.limiter = Limiter(rate)
        self.stats = {"requests": 0, "429": 0, "retries": 0, "bad": 0}
        self.slock = threading.Lock()
        self.wlock = threading.Lock()  # sqlite is single-writer; serialise writes
        self.stop = threading.Event()

    # ---- http
    def get(self, path, params=None):
        url = self.base + path + ("?" + urllib.parse.urlencode(params) if params else "")
        self.limiter.wait()
        with self.slock:
            self.stats["requests"] += 1
        try:
            with urllib.request.urlopen(url, timeout=TIMEOUT) as r:
                return r.status, json.loads(r.read()), r.headers
        except urllib.error.HTTPError as e:
            try:
                body = json.loads(e.read())
            except Exception:
                body = None
            return e.code, body, e.headers

    def get_json(self, path, key):
        """Startup calls get the same patience as pages: 429 waits, 5xx and network errors back off."""
        for attempt in range(8):
            try:
                code, body, hdr = self.get(path)
                if code == 429:
                    self.limiter.pause(float(hdr.get("Retry-After") or 1)); continue
                if code == 200 and isinstance(body, dict) and isinstance(body.get(key), list):
                    return body[key]
            except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError):
                pass
            time.sleep(min(0.5 * 2 ** attempt, 5))
        raise SystemExit("could not read %s after 8 tries; is the platform running?" % path)

    def fetch_page(self, store, kw, day, page):
        """Returns validated body or raises after MAX_TRIES. Honours Retry-After, backs off on 5xx/timeouts/invalid."""
        last = None
        for attempt in range(MAX_TRIES):
            try:
                code, body, hdr = self.get("/v1/search", {"store": store, "keyword": kw, "day": day, "page": page})
                if code == 429:
                    ra = float(hdr.get("Retry-After") or 1)
                    with self.slock:
                        self.stats["429"] += 1
                    self.limiter.pause(ra)   # every worker waits through the limiter, so we do not sleep twice
                    last = "429"
                    continue
                if code == 400:
                    raise BadResponse("HTTP 400 (bad request, will not retry)")
                if code != 200:
                    raise BadResponse("HTTP %d" % code)
                validate(body, store, kw, day, page)
                return body
            except BadResponse as e:
                last = str(e)
                with self.slock:
                    self.stats["bad"] += 1
                if "will not retry" in last:
                    break
            except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as e:
                last = "network: %s" % type(e).__name__
            with self.slock:
                self.stats["retries"] += 1
            time.sleep(min(0.4 * 2 ** attempt, 4))
        raise BadResponse("gave up after %d tries: %s" % (MAX_TRIES, last))

    # ---- storage
    def write(self, con, sql, args=()):
        with self.wlock:
            con.execute(sql, args)
            con.commit()

    def save_page(self, con, store, kw, day, page, body):
        with self.wlock:
            con.execute("BEGIN")
            con.execute("INSERT OR REPLACE INTO pages VALUES(?,?,?,?,?,?,?,?,?)",
                        (store, kw, day, page, body["total"], int(body["has_next"]), len(body["results"]), now(), json.dumps(body)))
            for r in body["results"]:
                con.execute("INSERT OR REPLACE INTO results VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                            (store, kw, day, r["position"], page, r["product_id"], r["title"], r["brand"], r["price"],
                             r["mrp"], None if r.get("in_stock") is None else int(r["in_stock"]), int(bool(r["sponsored"]))))
            con.commit()

    # ---- one search = all its pages, continuing from the first missing page
    def do_search(self, store, kw, day):
        if self.stop.is_set():
            return "stopped"
        con = db.connect(self.dbpath)
        have = {r[0]: (r[1], r[2]) for r in con.execute(
            "SELECT page,total,has_next FROM pages WHERE store_id=? AND keyword=? AND day=?", (store, kw, day))}
        self.write(con, "UPDATE searches SET attempts=attempts+1, updated_at=? WHERE store_id=? AND keyword=? AND day=?",
                   (now(), store, kw, day))
        page, total, err = 1, None, None
        while page <= 3:
            if page in have:
                total, has_next = have[page]
                if not has_next:
                    break
                page += 1
                continue
            try:
                body = self.fetch_page(store, kw, day, page)
            except BadResponse as e:
                err = "page %d: %s" % (page, e)
                self.write(con, "INSERT INTO crawl_events VALUES(?,?,?,?,?,?,?)", (now(), store, kw, day, page, "page_failed", str(e)))
                break
            self.save_page(con, store, kw, day, page, body)
            total = body["total"]
            if not body["has_next"]:
                break
            page += 1
        n = con.execute("SELECT count(*) FROM pages WHERE store_id=? AND keyword=? AND day=?", (store, kw, day)).fetchone()[0]
        if err is None and page > 3:
            err = "has_next still true after page 3: results beyond page 3 not fetched"
        if err is None:
            status = "complete"
        else:
            status = "partial" if n else "failed"
        self.write(con, "UPDATE searches SET status=?, total=?, pages_ok=?, last_error=?, updated_at=? WHERE store_id=? AND keyword=? AND day=?",
                   (status, total, n, err, now(), store, kw, day))
        con.close()
        return status

    def run(self, workers=4, retry_failed=False, limit=None, day=None, store=None):
        con = db.connect(self.dbpath)
        stores = self.get_json("/v1/stores", "stores")
        kws = self.get_json("/v1/keywords", "keywords")
        with self.wlock:
            for s in stores:
                con.execute("INSERT OR REPLACE INTO stores VALUES(?,?,?,?,?)", (s["store_id"], s["name"], s["city"], s["lat"], s["lng"]))
            for k in kws:
                con.execute("INSERT OR REPLACE INTO keywords VALUES(?,?)", (k["keyword"], k["monthly_searches"]))
            for s in stores:
                for k in kws:
                    for d in DAYS:
                        con.execute("INSERT OR IGNORE INTO searches(store_id,keyword,day) VALUES(?,?,?)", (s["store_id"], k["keyword"], d))
            con.commit()
        cond, args = [], []
        if day:
            cond.append("day=?"); args.append(day)
        if store:
            st = store.split(",")
            cond.append("store_id IN (%s)" % ",".join("?" * len(st))); args += st
        cond.append("status!='complete'")
        if not retry_failed:
            cond.append("attempts<?"); args.append(MAX_ATTEMPTS)
        todo = con.execute("SELECT store_id,keyword,day FROM searches WHERE " + " AND ".join(cond) + " ORDER BY day,store_id,keyword", args).fetchall()
        if limit:
            todo = todo[:limit]
        done_before = con.execute("SELECT count(*) FROM searches WHERE status='complete'").fetchone()[0]
        self.log("todo=%d already complete=%d" % (len(todo), done_before))
        con.close()
        counts = {}
        ex = ThreadPoolExecutor(workers)
        try:
            for i, st in enumerate(ex.map(lambda t: self.do_search(*t), [tuple(t) for t in todo]), 1):
                counts[st] = counts.get(st, 0) + 1
                if i % 100 == 0:
                    self.log("progress %d/%d %s" % (i, len(todo), counts))
        except KeyboardInterrupt:
            self.log("Ctrl+C: stopping after in-flight searches; progress is saved, run again to resume")
            self.stop.set()
        finally:
            ex.shutdown(wait=True, cancel_futures=True)
        self.log("finished %s stats=%s" % (counts, self.stats))
        return counts


def main(argv=None):
    ap = argparse.ArgumentParser(description="Crawl QuickShelf into SQLite. Safe to kill and re-run.")
    ap.add_argument("--base", default="http://127.0.0.1:8765")
    ap.add_argument("--db", default="peakfuel.db")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--rate", type=float, default=8.0, help="max requests per second")
    ap.add_argument("--retry-failed", action="store_true", help="also retry searches that exhausted their attempts")
    ap.add_argument("--limit", type=int, help="only crawl this many searches (for tests)")
    ap.add_argument("--day", help="only this day, YYYY-MM-DD")
    ap.add_argument("--store", help="only these stores, comma separated, e.g. S01,S02")
    a = ap.parse_args(argv)
    Crawler(a.base, a.db, a.rate, log=lambda m: print(m, flush=True)).run(a.workers, a.retry_failed, a.limit, a.day, a.store)


if __name__ == "__main__":
    main()
