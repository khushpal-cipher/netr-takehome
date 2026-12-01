"""FIXTURE RUN, NOT ZEPTO DATA. Tests zepto/crawl.py's failure handling and CSV writer against a local invented server
(tests/fixture_zepto_like/server.py). Passing proves the crawler stops on the challenge shape we observed, waits for Retry-After,
rejects a response for the wrong store, writes blanks for unknown values and resumes. It proves nothing about Zepto's real
endpoints, JSON, location setting, rate limits or terms. Output goes to a temp dir and is never committed.
Run: python tests/test_fixture_zepto_like.py"""
import csv, json, os, sys, tempfile, threading, time, unittest, urllib.error
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "zepto")); sys.path.insert(0, os.path.join(ROOT, "tests", "fixture_zepto_like"))
import crawl as zc, server as fx

print("FIXTURE RUN, NOT ZEPTO DATA")


def parse(body):
    d = json.loads(body)
    assert d.get("fixture") is True
    return d["store_id"], [{"product": i["name"], "brand": i["brand"], "sponsored": "yes" if i["sponsored"] else "no", "price": i["price"],
                            "in stock": "yes" if i["in_stock"] else "no", "units available": i["units_available"]} for i in d["items"]]


class T(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = fx.serve(0); cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.tmpl = "http://127.0.0.1:%d/fixture/search?q={query}&store={store_id}" % cls.port
        cls.sleeps = []

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def setUp(self):
        fx.SEEN.clear(); self.sleeps = []; self.out = os.path.join(tempfile.mkdtemp(), "fixture_out.csv")

    def run_crawl(self, kws, **kw):
        plan = [("FIXTURE locality", "FX-1", k) for k in kws]
        return zc.crawl(self.tmpl, self.out, parse, searches=plan, gap=0, sleep=self.sleeps.append, log=lambda m: None, **kw)

    def rows(self):
        with open(self.out, newline="") as f:
            return list(csv.DictReader(f))

    def test_csv_columns_blanks_and_positions(self):
        self.assertEqual(self.run_crawl(["alpha"])[0], "done")
        with open(self.out) as f:
            self.assertEqual(f.readline().strip().split(","), zc.COLUMNS)
        r = self.rows()
        self.assertEqual([x["position"] for x in r], ["1", "2", "3"])
        self.assertTrue(all(x["units available"] == "" for x in r))   # unknown is blank, never 0
        self.assertTrue(all(x["crawled_at"].endswith("Z") and "T" in x["crawled_at"] for x in r))

    def test_challenge_stops_with_no_rows(self):
        status, _ = self.run_crawl(["challenge", "alpha"])
        self.assertEqual(status, "challenged"); self.assertEqual(self.rows(), [])

    def test_429_waits_for_retry_after(self):
        self.assertEqual(self.run_crawl(["rate"])[0], "done")
        self.assertEqual(fx.SEEN["rate"], 2); self.assertTrue(any(s >= 2 for s in self.sleeps))

    def test_wrong_store_not_written(self):
        status, stats = self.run_crawl(["wrongstore"])
        self.assertEqual(stats["not_measured"], 1); self.assertEqual(self.rows(), [])

    def test_empty_result_is_a_real_zero(self):
        status, stats = self.run_crawl(["empty"])
        self.assertEqual((stats["zero"], stats["not_measured"]), (1, 0)); self.assertEqual(self.rows(), [])

    def test_timeout_is_retried(self):   # the first call raises TimeoutError (simulated in the client, not by the server)
        orig = zc.get
        zc.get = lambda url: (_ for _ in ()).throw(TimeoutError()) if fx.SEEN.get("slow", 0) == 0 and not fx.SEEN.update(slow=1) else orig(url)
        try:
            self.assertEqual(self.run_crawl(["slow"])[0], "done")
        finally:
            zc.get = orig
        self.assertEqual(len(self.rows()), 3)

    def test_resume_equals_uninterrupted(self):
        kws = ["alpha", "beta", "gamma", "delta"]
        self.run_crawl(kws)
        full = self.rows()
        self.out = os.path.join(tempfile.mkdtemp(), "fixture_out.csv")
        self.assertEqual(self.run_crawl(kws, max_searches=2)[0], "stopped")
        self.run_crawl(kws)
        norm = lambda rs: [{k: v for k, v in r.items() if k != "crawled_at"} for r in rs]
        self.assertEqual(norm(self.rows()), norm(full))

    def test_refuses_real_output_path(self):
        with self.assertRaises(SystemExit):
            zc.crawl(self.tmpl, os.path.join(ROOT, "zepto", "zepto_results.csv"), parse, searches=[], gap=0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
