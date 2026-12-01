"""Trust checks. Run before anything is shown. Output says what was measured and what was not.

Levels per (store, keyword, day) search:
  full      every page fetched and valid (count == total, positions 1..total in order)
  top8      page 1 valid but a later page is missing. Top-8 visibility is measurable, totals/deeper ranks are not.
  none      no valid page. NOT MEASURED. Never treated as zero.
A search with total = 0 is a real answer ("no results"). It has no slots, so it is left out of visibility averages
and listed separately.
"""
import json

BRAND = "Peakfuel"
MIN_COVERAGE = 0.9   # one gate, used by the page, the trust flag and the headline day


def duplicate_stores(con):
    """Stores with identical coordinates (same physical store listed twice) and identical data are double counting."""
    rows = con.execute("SELECT store_id,name,lat,lng FROM stores ORDER BY store_id").fetchall()
    seen, dups = {}, []
    for s in rows:
        key = (round(s["lat"], 4), round(s["lng"], 4))
        if key in seen:
            keep = seen[key]
            same = con.execute("""
              SELECT count(*), sum(a.product_id=b.product_id AND a.sponsored=b.sponsored)
              FROM results a JOIN results b ON a.keyword=b.keyword AND a.day=b.day AND a.position=b.position
              WHERE a.store_id=? AND b.store_id=?""", (keep, s["store_id"])).fetchone()
            ident = (same[0] or 0) > 0 and same[1] == same[0]
            dups.append({"store_id": s["store_id"], "name": s["name"], "same_as": keep, "identical_results": bool(ident)})
        else:
            seen[key] = s["store_id"]
    return dups


def build_views(con):
    """Views are the ONLY thing the page and the ask-box read. Duplicate stores are dropped here, once."""
    dup_ids = [d["store_id"] for d in duplicate_stores(con) if d["identical_results"]]
    excl = ",".join("'%s'" % d for d in dup_ids) or "''"
    con.executescript("""
    DROP VIEW IF EXISTS snapshots; DROP VIEW IF EXISTS top8; DROP VIEW IF EXISTS active_stores;
    CREATE VIEW active_stores AS SELECT store_id, name, city FROM stores WHERE store_id NOT IN (%s);
    CREATE VIEW snapshots AS
      SELECT se.store_id, st.name AS store, st.city, se.keyword, k.monthly_searches, se.day, se.total,
             CASE WHEN se.status='complete' THEN 'full' ELSE 'top8' END AS level
      FROM searches se JOIN stores st USING(store_id) JOIN keywords k USING(keyword)
      WHERE EXISTS (SELECT 1 FROM pages p WHERE p.store_id=se.store_id AND p.keyword=se.keyword AND p.day=se.day AND p.page=1)
        AND se.store_id NOT IN (%s);
    CREATE VIEW top8 AS
      SELECT s.store_id, s.store, s.city, s.keyword, s.monthly_searches, s.day, r.position, r.product_id, r.title, r.brand,
             r.price, r.mrp, r.in_stock, r.sponsored, (r.brand='%s') AS is_peakfuel
      FROM snapshots s JOIN results r ON r.store_id=s.store_id AND r.keyword=s.keyword AND r.day=s.day AND r.position<=8;
    """ % (excl, excl, BRAND))
    return dup_ids


def run_checks(con):
    dup_ids = build_views(con)
    nstores = con.execute("SELECT count(*) FROM stores").fetchone()[0] - len(dup_ids)
    nkw = con.execute("SELECT count(*) FROM keywords").fetchone()[0]
    days = [r[0] for r in con.execute("SELECT DISTINCT day FROM searches ORDER BY day")]
    expected_per_day = nstores * nkw
    per_day = []
    for d in days:
        r = con.execute("""SELECT sum(level='full'), sum(level='top8'), sum(total=0) FROM snapshots WHERE day=?""", (d,)).fetchone()
        full, top8, empty = (r[0] or 0), (r[1] or 0), (r[2] or 0)
        per_day.append({"day": d, "expected": expected_per_day, "full": full, "top8_only": top8,
                        "not_measured": expected_per_day - full - top8, "no_results": empty,
                        "coverage": round((full + top8) / expected_per_day, 3) if expected_per_day else 0})
    skip = ",".join("'%s'" % d for d in dup_ids or [""])
    not_measured = [dict(r) for r in con.execute("""
        SELECT se.store_id, se.keyword, se.day, se.status, se.last_error FROM searches se
        WHERE se.status!='complete' AND se.store_id NOT IN (%s)
          AND NOT EXISTS (SELECT 1 FROM pages p WHERE p.store_id=se.store_id AND p.keyword=se.keyword AND p.day=se.day AND p.page=1)
        ORDER BY se.day, se.store_id, se.keyword""" % skip)]
    top8_only = [dict(r) for r in con.execute("""
        SELECT se.store_id, se.keyword, se.day, se.last_error FROM searches se
        WHERE se.status!='complete' AND se.store_id NOT IN (%s)
          AND EXISTS (SELECT 1 FROM pages p WHERE p.store_id=se.store_id AND p.keyword=se.keyword AND p.day=se.day AND p.page=1)
        ORDER BY se.day, se.store_id, se.keyword""" % skip)]
    empties = [dict(r) for r in con.execute("""SELECT DISTINCT city, keyword FROM snapshots WHERE total=0 ORDER BY 1,2""")]
    oos_null = con.execute("SELECT count(*) FROM results WHERE in_stock IS NULL").fetchone()[0]
    dupes = con.execute("""SELECT count(*) FROM (SELECT store_id,keyword,day,product_id FROM results
                           GROUP BY 1,2,3,4 HAVING count(*)>1)""").fetchone()[0]
    events = [dict(r) for r in con.execute("SELECT kind, count(*) n FROM crawl_events GROUP BY kind")]
    rep = {"days": per_day, "duplicate_stores_excluded": [d for d in duplicate_stores(con)],
           "searches_not_measured": not_measured, "searches_top8_only": top8_only, "keyword_city_with_no_results": empties,
           "results_with_unknown_stock": oos_null, "searches_with_repeated_product": dupes,
           "crawl_events": events,
           "expected_per_day": expected_per_day}
    exp = expected_per_day * len(days)
    rep["overall_coverage"] = round(sum(x["full"] + x["top8_only"] for x in per_day) / exp, 3) if exp else 0   # first page measured (top-8 numbers valid)
    rep["full_coverage"] = round(sum(x["full"] for x in per_day) / exp, 3) if exp else 0                       # every page measured
    rep["trustworthy"] = rep["overall_coverage"] >= MIN_COVERAGE and all(x["coverage"] >= MIN_COVERAGE for x in per_day[-2:])
    return rep


if __name__ == "__main__":
    import sys
    from . import db
    c = db.connect(sys.argv[1] if len(sys.argv) > 1 else "peakfuel.db")
    print(json.dumps(run_checks(c), indent=1))
