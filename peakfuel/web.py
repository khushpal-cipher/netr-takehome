"""The one page + ask-box endpoint. Stdlib http.server. Reads only from SQLite views after the trust checks pass."""
import argparse, html, json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import db, checks, metrics, ask

pct = lambda x: "n/a" if x is None else "%.1f%%" % (x * 100)
sgn = lambda x: "n/a" if x is None else ("%+.1f pts" % (x * 100))


def build(dbpath):
    con = db.connect(dbpath)
    rep = checks.run_checks(con)
    d = {"checks": rep}
    if not rep["trustworthy"]:
        return con, d
    h = metrics.headline(con)
    days = [x["day"] for x in metrics.daily(con) if x["coverage"] >= 0.8]
    base = days[-8:-1]
    d.update(h=h, base=base,
             kw=sorted(metrics.movers(con, h["day"], base, "keyword"), key=lambda r: r["organic_change"] * 1 + r["sponsored_change"])[:5],
             st=sorted(metrics.movers(con, h["day"], base, "store"), key=lambda r: r["organic_change"] + r["sponsored_change"])[:5],
             stock=metrics.stock_alerts(con, h["day"]), take=metrics.competitor_takeover(con, h["day"], base),
             daily=metrics.daily(con))
    return con, d


def message(d):
    """One clear message, the 30 second read."""
    h = d["h"]
    if not h["prior_days_avg"]:
        return "Peakfuel first-screen visibility on %s." % h["day"]
    ch = h["organic"] - h["prior_days_avg"]["organic"]
    word = "down" if ch < -0.005 else "up" if ch > 0.005 else "flat"
    why = []
    if d["take"]:
        t = d["take"][0]
        why.append("%s ads took more top slots in %s on '%s' since %s" % (t["brand"], t["city"], t["keyword"], t["since"]))
    if d["stock"]:
        why.append("%d Peakfuel product listing(s) are out of stock" % len(d["stock"]))
    return "Organic visibility is %s (%s vs the prior %d days)%s" % (word, sgn(ch), h["prior_days_avg"]["days"],
                                                                    (". Likely causes: " + "; ".join(why) + ".") if why else ".")


def page(d):
    e = html.escape
    c = d["checks"]
    if not c["trustworthy"]:
        return "<h1>Data not trusted</h1><p>Coverage is %s. Nothing is shown until the crawl completes.</p>" % pct(c["overall_coverage"])
    h = d["h"]
    nm = len(c["searches_not_measured"])
    part = sum(1 for x in c["days"] for _ in [0] if x["top8_only"])
    trust = ("First page measured for %s of expected searches; every page measured for %s. %d searches not measured at all "
             "(excluded, never counted as zero). %d searches have only the first page (top-8 numbers valid, deeper ranks unknown). "
             "Searches with no results are left out of the shares (a share of nothing is not a 0). Duplicate store(s) left out: %s. "
             "No results at all (real, excluded): %s.") % (
        pct(c["overall_coverage"]), pct(c["full_coverage"]), nm, len(c["searches_top8_only"]),
        ", ".join("%s = %s" % (x["store_id"], x["same_as"]) for x in c["duplicate_stores_excluded"]) or "none",
        ", ".join("%s / %s" % (x["city"], x["keyword"]) for x in c["keyword_city_with_no_results"]) or "none")

    def tbl(rows, cols):
        return "<table><tr>%s</tr>%s</table>" % ("".join("<th>%s</th>" % e(a) for a, _ in cols),
                                                "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % e(str(f(r))) for _, f in cols) for r in rows)) if rows else "<p>None.</p>"
    avg = h["prior_days_avg"]
    spark = "".join("<span title='%s organic %s'>%s</span>" % (x["day"], pct(x["organic"]), ["&#9601;","&#9602;","&#9603;","&#9604;","&#9605;","&#9606;","&#9607;","&#9608;"][max(0, min(7, int(x["organic"] * 20)))]) for x in d["daily"])
    return """<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Peakfuel morning</title>
<style>body{font:15px system-ui;max-width:880px;margin:20px auto;padding:0 12px}h1{font-size:20px}.msg{font-size:18px;background:#eef;padding:12px;border-radius:6px}
.trust{background:#ffe;padding:8px;font-size:13px;border:1px solid #cc9}table{border-collapse:collapse;margin:6px 0}td,th{border:1px solid #ccc;padding:3px 8px;text-align:left}
.k{display:inline-block;margin:8px 20px 8px 0}.k b{font-size:24px;display:block}#a{width:70%%;font-size:16px;padding:8px}#ab{font-size:16px;padding:8px 18px}.out{white-space:pre-wrap;background:#eaf6ea;border:1px solid #8c8;padding:10px;margin-top:8px;font-size:14px}.out[hidden]{display:none}</style>
<h1>Peakfuel: search visibility, %(day)s (latest measured day)</h1>
<div class=msg>%(msg)s</div>
<form id=askf onsubmit="return go(event)"><h2 style="margin:12px 0 4px">Ask a question about this data</h2>
<input id=a placeholder="Type a question, e.g. how did we do on protein bar this week?" autocomplete=off> <button id=ab type=submit>Ask</button>
<div id=out class=out hidden></div></form>
<script>async function go(ev){ev.preventDefault();const o=document.getElementById('out'),b=document.getElementById('ab'),q=document.getElementById('a').value.trim();
if(!q){o.hidden=false;o.textContent='Type a question first, then press Ask.';return false}
o.hidden=false;o.textContent='Working on it...';b.disabled=true;
try{const r=await fetch('/ask',{method:'POST',body:q});const j=await r.json();
o.textContent='Q: '+q+'\\n\\n'+(j.text||j.answer||JSON.stringify(j))+(j.sql?'\\n\\nSQL used ('+j.mode+'):\\n'+j.sql:(j.mode?'\\n\\n('+j.mode+')':''))}
catch(e){o.textContent='Sorry, that did not work: '+e}
b.disabled=false;o.scrollIntoView({block:'nearest'});return false}</script>
<div class=trust><b>What was measured:</b> %(trust)s</div>
<div><span class=k><b>%(org)s</b>organic first-screen share<br>vs prior %(nd)s-day avg: %(orgch)s</span>
<span class=k><b>%(spo)s</b>sponsored first-screen share<br>vs prior avg: %(spoch)s</span>
<span class=k>Trend (organic, 14 days)<br><b style="letter-spacing:2px">%(spark)s</b></span></div>
<p style=font-size:12px>Share = Peakfuel slots among the top 8, weighted by monthly searches, coverage %(cov)s. Organic and sponsored are never added together.</p>
<h2>Where we lost ground (vs prior days)</h2><b>Keywords</b>%(kw)s<b>Stores</b>%(st)s
<h2>Why: competitors</h2>%(take)s
<h2>Out of stock that should not be</h2>%(stock)s
""" % dict(
        day=h["day"], msg=e(message(d)), trust=e(trust), org=pct(h["organic"]), spo=pct(h["sponsored"]),
        nd=avg["days"] if avg else 0, orgch=sgn(h["organic"] - avg["organic"]) if avg else "n/a",
        spoch=sgn(h["sponsored"] - avg["sponsored"]) if avg else "n/a", spark=spark, cov=pct(h["coverage"]),
        kw=tbl(d["kw"], [("Keyword", lambda r: r["keyword"]), ("Organic", lambda r: pct(r["organic"])), ("Change", lambda r: sgn(r["organic_change"])),
                         ("Sponsored", lambda r: pct(r["sponsored"])), ("Change", lambda r: sgn(r["sponsored_change"]))]),
        st=tbl(d["st"], [("Store", lambda r: r["store"]), ("Organic", lambda r: pct(r["organic"])), ("Change", lambda r: sgn(r["organic_change"])),
                         ("Sponsored", lambda r: pct(r["sponsored"])), ("Change", lambda r: sgn(r["sponsored_change"]))]),
        take=tbl(d["take"], [("Brand", lambda r: r["brand"]), ("City", lambda r: r["city"]), ("Keyword", lambda r: r["keyword"]),
                             ("Ad slots per search now", lambda r: r["ad_slots_per_search_now"]), ("Normal", lambda r: r["ad_slots_per_search_normal"]), ("Since", lambda r: r["since"])]),
        stock=tbl(d["stock"], [("Product", lambda r: r["title"]), ("Store", lambda r: r["store"]), ("Out since", lambda r: r["since"]),
                               ("Best position", lambda r: r["best_position"])]))


def serve(dbpath, port):
    con, d = build(dbpath)
    dbpath_ = dbpath

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): pass

        def reply(self, code, body, ctype):
            b = body.encode()
            self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(b)))
            self.end_headers(); self.wfile.write(b)

        def do_GET(self):
            self.reply(200, page(d), "text/html; charset=utf-8")

        def do_POST(self):
            q = self.rfile.read(int(self.headers.get("Content-Length", 0))).decode()
            r = ask.answer(q, dbpath_)
            self.reply(200, json.dumps(r), "application/json")
    print("Peakfuel page on http://127.0.0.1:%d" % port, flush=True)
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="peakfuel.db"); ap.add_argument("--port", type=int, default=8080)
    a = ap.parse_args()
    serve(a.db, a.port)
