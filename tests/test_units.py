"""Unit tests on a tiny hand-made database. Run: python -m unittest discover -s tests"""
import os, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from peakfuel import db, checks, metrics, crawl


def make():
    con = db.connect(os.path.join(tempfile.mkdtemp(), "t.db"))
    con.execute("INSERT INTO stores VALUES('S1','A','Bengaluru',1,1),('S2','B','Bengaluru',2,2)")
    con.execute("INSERT INTO keywords VALUES('k1',100),('k2',300)")
    for s in ("S1", "S2"):
        for k in ("k1", "k2"):
            con.execute("INSERT INTO searches(store_id,keyword,day,status,total,pages_ok) VALUES(?,?,'2026-11-01','complete',8,1)", (s, k))
            con.execute("INSERT INTO pages VALUES(?,?,'2026-11-01',1,8,0,8,'t','{}')", (s, k))
            for pos in range(1, 9):
                brand = "Peakfuel" if (s, k, pos) in (("S1", "k1", 1), ("S1", "k1", 2), ("S1", "k2", 3)) else "Other"
                spons = 1 if (s, k, pos) == ("S1", "k1", 1) else 0
                con.execute("INSERT INTO results VALUES(?,?,'2026-11-01',?,1,?,?,?,10,10,1,?)", (s, k, pos, "P%d" % pos, "t", brand, spons))
    con.commit()
    return con


class T(unittest.TestCase):
    def test_validate_rejects_missing_total_and_wrong_store(self):
        with self.assertRaises(crawl.BadResponse):
            crawl.validate({"store_id": "S1", "keyword": "k", "day": "d", "page": 1, "has_next": False, "results": []}, "S1", "k", "d", 1)
        with self.assertRaises(crawl.BadResponse):
            crawl.validate({"store_id": "S9", "keyword": "k", "day": "d", "page": 1, "total": 0, "has_next": False, "results": []}, "S1", "k", "d", 1)
        crawl.validate({"store_id": "S1", "keyword": "k", "day": "d", "page": 1, "total": 0, "has_next": False, "results": []}, "S1", "k", "d", 1)

    def test_validate_rejects_short_page(self):
        with self.assertRaises(crawl.BadResponse):
            crawl.validate({"store_id": "S1", "keyword": "k", "day": "d", "page": 1, "total": 20, "has_next": True, "results": []}, "S1", "k", "d", 1)

    def test_weighted_share_and_organic_sponsored_split(self):
        con = make(); checks.build_views(con)
        r = metrics.share_by(con, "day")[0]
        # k1: 1 organic + 1 sponsored of 8; k2: 1 organic of 8. Both stores identical? only S1 has peakfuel.
        # S1: k1 org 1/8 spo 1/8, k2 org 1/8 ; S2: none. weights k1=100, k2=300 per store.
        # organic = (100*.125 + 300*.125 + 0 + 0) / 800 = 0.0625 ; sponsored = (100*.125)/800 = 0.015625
        self.assertAlmostEqual(r["organic"], 0.0625); self.assertAlmostEqual(r["sponsored"], 0.015625)

    def test_unmeasured_is_not_zero(self):
        con = make()
        con.execute("DELETE FROM pages WHERE store_id='S2'"); con.execute("UPDATE searches SET status='failed' WHERE store_id='S2'"); con.commit()
        checks.build_views(con)
        r = metrics.share_by(con, "day")[0]   # S2 excluded, not counted as 0: weights only S1 (400)
        self.assertEqual(r["weight"], 400); self.assertAlmostEqual(r["organic"], 0.125)
        rep = checks.run_checks(con)
        self.assertEqual(rep["days"][0]["not_measured"], 2)

    def test_zero_result_search_has_no_slots(self):
        con = make()
        con.execute("UPDATE pages SET total=0, n_results=0 WHERE store_id='S2' AND keyword='k1'")
        con.execute("UPDATE searches SET total=0 WHERE store_id='S2' AND keyword='k1'")
        con.execute("DELETE FROM results WHERE store_id='S2' AND keyword='k1'"); con.commit()
        checks.build_views(con)
        r = metrics.share_by(con, "day")[0]
        self.assertEqual(r["snapshots"], 3)


class AskSafety(unittest.TestCase):
    """The ask-box connection must not read raw tables, schema, pragmas, or attach/write anything."""
    DB = os.environ.get("PEAKFUEL_DB", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "peakfuel.db"))

    @unittest.skipUnless(os.path.exists(DB), "needs a crawled peakfuel.db")
    def test_forbidden_sql_is_blocked(self):
        from peakfuel import ask
        for bad in ["SELECT * FROM searches", "SELECT raw FROM pages", "SELECT * FROM results", "SELECT * FROM sqlite_master",
                    "SELECT * FROM pragma_table_info('pages')", "ATTACH DATABASE 'x.db' AS x", "DELETE FROM results",
                    "SELECT 1; DROP TABLE results", "WITH x AS (SELECT * FROM crawl_events) SELECT * FROM x"]:
            with self.assertRaises(Exception, msg=bad):
                ask.run_sql(self.DB, bad)
        cols, rows = ask.run_sql(self.DB, "SELECT count(*) FROM snapshots")
        self.assertGreater(rows[0][0], 0)


if __name__ == "__main__":
    unittest.main()
