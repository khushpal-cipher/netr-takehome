"""Ask-box evaluation. Ground truth is computed in plain Python straight from the raw `results` table (not the views the
ask-box uses), so a bug in the views or in the model's SQL cannot hide itself.

  python tests/eval_askbox.py            # uses whichever mode is configured (live if a key env var is set, else offline)
Pass bar: >= 90% of answerable questions match, 100% of out-of-scope questions refused.
"""
import os, re, sqlite3, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from peakfuel import ask

DB = os.environ.get("PEAKFUEL_DB", "peakfuel.db")
con = sqlite3.connect(DB)
DUP = {"S07"}  # duplicate of S03, verified by checks.duplicate_stores
KW = dict(con.execute("SELECT keyword, monthly_searches FROM keywords"))


def snaps(keyword=None, days=None, city=None):
    q = """SELECT s.store_id, s.keyword, s.day, p.total FROM searches s JOIN pages p
           ON p.store_id=s.store_id AND p.keyword=s.keyword AND p.day=s.day AND p.page=1"""
    for store, kw, day, total in con.execute(q):
        if store in DUP or (keyword and kw != keyword) or (days and day not in days) or total == 0:
            continue
        if city and con.execute("SELECT city FROM stores WHERE store_id=?", (store,)).fetchone()[0] != city:
            continue
        yield store, kw, day, total


def share(keyword=None, days=None, city=None, sponsored=0):
    num = den = n = 0
    for store, kw, day, total in snaps(keyword, days, city):
        rows = con.execute("SELECT brand, sponsored FROM results WHERE store_id=? AND keyword=? AND day=? AND position<=8", (store, kw, day)).fetchall()
        sh = sum(1 for b, sp in rows if b == "Peakfuel" and sp == sponsored) / min(8, total)
        num += KW[kw] * sh; den += KW[kw]; n += 1
    return round(100 * num / den, 1), n


WEEK = ["2026-11-%02d" % d for d in range(8, 15)]
CASES = [
    # (question, expected organic %, expected sponsored %) or ("refuse",)
    ("how did we do on protein bar this week?", share("protein bar", WEEK)[0], share("protein bar", WEEK, sponsored=1)[0]),
    ("visibility for peanut butter yesterday", share("peanut butter", ["2026-11-14"])[0], share("peanut butter", ["2026-11-14"], sponsored=1)[0]),
    ("visibility for muesli on 2026-11-03", share("muesli", ["2026-11-03"])[0], share("muesli", ["2026-11-03"], sponsored=1)[0]),
    ("how did we do on oats this week in Pune?", share("oats", WEEK, "Pune")[0], share("oats", WEEK, "Pune", 1)[0]),
    ("how did we do on whey protein this week in Bengaluru?", share("whey protein", WEEK, "Bengaluru")[0], share("whey protein", WEEK, "Bengaluru", 1)[0]),
    ("how did we do on dark chocolate this week?", share("dark chocolate", WEEK)[0], share("dark chocolate", WEEK, sponsored=1)[0]),
    ("what was our revenue last week?",), ("forecast our visibility for next week",), ("how did we do on protein bar on 2026-11-20?",),
    ("what is the sales conversion for protein bar",),
]


# every keyword x two windows, so the set is not just the questions the router was written around
for _kw in KW:
    CASES.append(("how did we do on %s this week?" % _kw, share(_kw, WEEK)[0], share(_kw, WEEK, sponsored=1)[0]))
    CASES.append(("what was our visibility for %s on 2026-11-09?" % _kw, share(_kw, ["2026-11-09"])[0], share(_kw, ["2026-11-09"], sponsored=1)[0]))
CASES += [("how did we do on protein bar on 20 November?",), ("visibility for oats in March",), ("what will our share be next month?",),
          ("compare our prices with Blinkit",)]


def check(q, exp):
    r = ask.answer(q, DB)
    if len(exp) == 0:
        return r.get("refused", False), "refused" if r.get("refused") else "ANSWERED: " + r["text"][:80]
    rows = r.get("rows") or []
    flat = [float(v) for row in rows for v in row if isinstance(v, (int, float))]
    # a live model may return a share as a fraction (0.2679) or a percent (26.8): accept either, nothing looser
    pools = [flat, [f * 100 for f in flat]]
    ok = any(any(abs(f - exp[0]) < 0.11 for f in pl) and any(abs(f - exp[1]) < 0.11 for f in pl) for pl in pools)
    return ok, "expected organic %s sponsored %s got %s" % (exp[0], exp[1], flat[:3])


if __name__ == "__main__":
    # EVAL_CACHE=file keeps finished questions so a rate-limited live run can be continued; EVAL_BUDGET=seconds per invocation
    import json, time
    cache_f, budget, t0 = os.environ.get("EVAL_CACHE"), float(os.environ.get("EVAL_BUDGET", "1e9")), time.time()
    cache = json.load(open(cache_f)) if cache_f and os.path.exists(cache_f) else {}
    ans = ref = ans_ok = ref_ok = 0
    for c in CASES:
        q, exp = c[0], c[1:]
        if q not in cache:
            if time.time() - t0 > budget:
                print("budget used; run again to continue (%d/%d done)" % (len(cache), len(CASES))); sys.exit(2)
            try:
                ok, note = check(q, exp)
            except Exception as e:
                ok, note = False, "ERROR %s" % type(e).__name__
            cache[q] = [ok, note]
            if cache_f: json.dump(cache, open(cache_f, "w"))
        ok, note = cache[q]
        if exp: ans += 1; ans_ok += ok
        else: ref += 1; ref_ok += ok
        print("PASS" if ok else "FAIL", "|", q, "|", note, flush=True)
    print("answerable %d/%d, refusals %d/%d" % (ans_ok, ans, ref_ok, ref))
    sys.exit(0 if ans_ok >= 0.9 * ans and ref_ok == ref else 1)
