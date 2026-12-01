"""Metrics. Definitions (also in README):

slots(snapshot)   = min(8, total). The first screen is positions 1-8. A search with 0 results has no slots and is left out.
organic share     = Peakfuel organic slots / slots.      sponsored share = Peakfuel sponsored slots / slots.
                    They are always reported separately. We never add them into one number.
weighted share    = sum(monthly_searches * share) / sum(monthly_searches) over MEASURED snapshots only.
                    Stores count equally (the API gives no per-store volume). The weight and coverage are returned with it.
coverage          = measured weight / expected weight for that day. Unmeasured searches are excluded, never zero-filled.
"""
from .checks import BRAND, MIN_COVERAGE
from datetime import date

SHARE_SQL = """
SELECT {group} {sep}
       sum(monthly_searches * org) * 1.0 / sum(monthly_searches) AS organic,
       sum(monthly_searches * spo) * 1.0 / sum(monthly_searches) AS sponsored,
       sum(monthly_searches) AS weight, count(*) AS snapshots
FROM (
  SELECT t.store_id, t.store, t.city, t.keyword, t.monthly_searches, t.day,
         sum(CASE WHEN t.is_peakfuel AND t.sponsored=0 THEN 1 ELSE 0 END) * 1.0 / min(8, s.total) AS org,
         sum(CASE WHEN t.is_peakfuel AND t.sponsored=1 THEN 1 ELSE 0 END) * 1.0 / min(8, s.total) AS spo
  FROM top8 t JOIN snapshots s ON s.store_id=t.store_id AND s.keyword=t.keyword AND s.day=t.day
  WHERE s.total>0 {where}
  GROUP BY t.store_id, t.keyword, t.day
) {tail}
"""


def share_by(con, group, where="", params=()):
    sql = SHARE_SQL.format(group=group, sep="," if group else "", where=where,
                           tail=("GROUP BY " + group) if group else "")
    return [dict(r) for r in con.execute(sql, params)]


def expected_weight(con):
    """Total weight we would have if every store x keyword with a result list were measured (per day)."""
    nstores = con.execute("SELECT count(*) FROM active_stores").fetchone()[0]   # from the stores table, not from measured data
    return nstores * con.execute("SELECT sum(monthly_searches) FROM keywords").fetchone()[0]


def daily(con):
    exp = expected_weight(con)
    rows = share_by(con, "day")
    for r in rows:
        r["coverage"] = round(r["weight"] / exp, 3) if exp else 0
    return sorted(rows, key=lambda r: r["day"])


def headline(con, min_coverage=MIN_COVERAGE):
    """Latest day that is trustworthy enough to headline, its previous day, and the 7 days before it."""
    d = [x for x in daily(con) if x["coverage"] >= min_coverage]
    if not d:
        return None
    last = d[-1]
    prev = d[-2] if len(d) > 1 else None
    base = d[-8:-1]
    avg = None
    if base:
        w = sum(x["weight"] for x in base)
        avg = {"organic": sum(x["organic"] * x["weight"] for x in base) / w,
               "sponsored": sum(x["sponsored"] * x["weight"] for x in base) / w, "days": len(base)}
    return {"day": last["day"], "organic": last["organic"], "sponsored": last["sponsored"], "coverage": last["coverage"],
            "prev": prev, "prior_days_avg": avg}


def movers(con, day, base_days, dim):
    """Where did we lose ground: latest day vs the average of base_days, by keyword or store. Organic and sponsored apart."""
    if not base_days:
        return []
    ph = ",".join("?" * len(base_days))
    now = {r[dim]: r for r in share_by(con, dim, "AND t.day=?", (day,))}
    old = {r[dim]: r for r in share_by(con, dim, "AND t.day IN (%s)" % ph, tuple(base_days))}
    out = []
    for k, n in now.items():
        o = old.get(k)
        if not o:
            continue
        out.append({dim: k, "organic": n["organic"], "organic_change": n["organic"] - o["organic"],
                    "sponsored": n["sponsored"], "sponsored_change": n["sponsored"] - o["sponsored"],
                    "weight": n["weight"]})
    return out


def competitor_slots(con, day, base_days, keyword=None, store_id=None):
    """Competitor top-8 slots per MEASURED snapshot, now vs baseline. Days or stores that were not measured are not
    counted as zero: both sides divide by the number of measured snapshots in their own period."""
    f, p = "", []
    if keyword:
        f += " AND keyword=?"; p.append(keyword)
    if store_id:
        f += " AND store_id=?"; p.append(store_id)
    ph = ",".join("?" * len(base_days)) or "''"
    n_now = con.execute("SELECT count(*) FROM snapshots WHERE day=? AND total>0" + f, [day] + p).fetchone()[0]
    n_base = con.execute("SELECT count(*) FROM snapshots WHERE day IN (%s) AND total>0%s" % (ph, f), list(base_days) + p).fetchone()[0]
    if not n_now or not n_base:
        return []
    rows = con.execute("""SELECT brand, sponsored,
             sum(CASE WHEN day=? THEN 1 ELSE 0 END) * 1.0 / ? AS now_slots,
             sum(CASE WHEN day IN (%s) THEN 1 ELSE 0 END) * 1.0 / ? AS base_slots
           FROM top8 WHERE brand!=? %s GROUP BY brand, sponsored""" % (ph, f), [day, n_now] + list(base_days) + [n_base, BRAND] + p).fetchall()
    return [dict(r, change=r["now_slots"] - r["base_slots"]) for r in rows]


def competitor_takeover(con, day, base_days, min_gain=0.8):
    """Competitor ADS that gained the most top-8 slots per measured snapshot in a city x keyword vs baseline.
    Rates, not raw counts, so missing days are not read as zero. since = first day the rate stayed above the baseline by
    half the gain. (Sponsored slots only: organic takeovers are not covered, see README.)"""
    if not base_days:
        return []
    ph = ",".join("?" * len(base_days))
    now_n = {(r[0], r[1]): r[2] for r in con.execute("SELECT city, keyword, count(*) FROM snapshots WHERE day=? AND total>0 GROUP BY 1,2", (day,))}
    base_n = {(r[0], r[1]): r[2] for r in con.execute("SELECT city, keyword, count(*) FROM snapshots WHERE day IN (%s) AND total>0 GROUP BY 1,2" % ph, list(base_days))}
    rows = con.execute("""SELECT brand, city, keyword,
        sum(CASE WHEN day=? AND sponsored=1 THEN 1 ELSE 0 END) AS now_c,
        sum(CASE WHEN day IN (%s) AND sponsored=1 THEN 1 ELSE 0 END) AS base_c
      FROM top8 WHERE brand!=? GROUP BY brand, city, keyword""" % ph, [day] + list(base_days) + [BRAND]).fetchall()
    out = []
    for r in rows:
        k = (r["city"], r["keyword"])
        if not now_n.get(k) or not base_n.get(k):
            continue
        now_r, base_r = r["now_c"] / now_n[k], r["base_c"] / base_n[k]
        if now_r - base_r < min_gain:
            continue
        perday = con.execute("""SELECT t.day, sum(t.sponsored=1) * 1.0 / (SELECT count(*) FROM snapshots s WHERE s.city=? AND s.keyword=? AND s.day=t.day AND s.total>0)
                                FROM top8 t WHERE t.brand=? AND t.city=? AND t.keyword=? GROUP BY t.day ORDER BY t.day""",
                             (r["city"], r["keyword"], r["brand"], r["city"], r["keyword"])).fetchall()
        thr = base_r + (now_r - base_r) / 2
        since = None
        have = dict(perday)   # a measured day with no ads from this brand is 0, not skipped
        mdays = [x[0] for x in con.execute("SELECT DISTINCT day FROM snapshots WHERE city=? AND keyword=? AND total>0 AND day<=? ORDER BY day", (r["city"], r["keyword"], day))]
        perday = [(d_, have.get(d_) or 0.0) for d_ in mdays]
        for d_, v in reversed(perday):
            if v is not None and v >= thr:
                since = d_
            else:
                break
        out.append({"brand": r["brand"], "city": r["city"], "keyword": r["keyword"], "ad_slots_per_search_now": round(now_r, 2),
                    "ad_slots_per_search_normal": round(base_r, 2), "since": since, "gain": now_r - base_r})
    return sorted(out, key=lambda x: -x["gain"])[:5]


def stock_alerts(con, day, window=4, min_out=3, max_gap_days=3):
    """Peakfuel products that are out of stock at a store NOW and stayed out of stock: out in at least `min_out` of their last
    `window` sighting-days, and the latest sighting is out. A sighting = the product appears in any result list that day (any
    position); a day it is not listed is unknown, not 'in stock'. About 8% of rows are random one-off out-of-stock flips in this
    data, and one in-stock flip inside a real run does not hide it. best_position says whether it also sits on the first screen."""
    rows = con.execute("""SELECT r.store_id, sn.store, r.product_id, r.title, r.day, min(r.in_stock) AS any_out_flag, min(r.position) AS best
                          FROM results r JOIN (SELECT DISTINCT store_id, store, keyword, day FROM snapshots) sn
                               ON sn.store_id=r.store_id AND sn.keyword=r.keyword AND sn.day=r.day
                          WHERE r.brand=? AND r.day<=? AND r.in_stock IS NOT NULL
                          GROUP BY r.store_id, r.product_id, r.day""", (BRAND, day)).fetchall()
    by = {}
    for r in rows:
        by.setdefault((r["store_id"], r["product_id"]), []).append(r)
    ymd = lambda d: date(int(d[:4]), int(d[5:7]), int(d[8:10]))
    out = []
    for (sid, pid), obs in by.items():
        obs.sort(key=lambda r: r["day"])
        last = obs[-window:]
        outs = [r for r in last if r["any_out_flag"] == 0]   # in_stock 0 on that day (in any listing)
        if len(outs) < min_out or last[-1]["any_out_flag"] != 0:
            continue
        if (ymd(day) - ymd(last[-1]["day"])).days > max_gap_days:
            continue
        out.append({"product_id": pid, "title": last[-1]["title"], "store_id": sid, "store": last[-1]["store"],
                    "since": outs[0]["day"], "last_seen_out": last[-1]["day"], "out_sightings": len(outs), "of_last": len(last),
                    "best_position": min(r["best"] for r in outs)})
    return sorted(out, key=lambda x: (x["since"], x["store_id"]))
