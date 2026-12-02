"""The one page + ask-box endpoint. Stdlib http.server. Reads only from SQLite views after the trust checks pass."""
import argparse, html, json, re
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

MONTHS = {"11": "Nov"}


def _human(win):
    """'2026-11-08 to 2026-11-14' -> '8-14 Nov 2026'; '2026-11-14' -> '14 Nov 2026'."""
    ds = re.findall(r"\d{4}-\d{2}-\d{2}", win or "")
    if not ds:
        return "1-14 Nov 2026"
    f = lambda d: (int(d[8:]), MONTHS.get(d[5:7], d[5:7]), d[:4])
    if len(ds) == 1:
        a = f(ds[0]); return "%d %s %s" % a
    a, b = f(ds[0]), f(ds[1])
    return "%d-%d %s %s" % (a[0], b[0], b[1], b[2])


def _num(v):
    return ("%.1f" % v) if isinstance(v, float) else str(v)


def answer_view(question, dbpath):
    """Plain-English wrapper around ask.answer: one sentence, a few key numbers, details folded away."""
    r = ask.answer(question, dbpath)
    mode = r.get("mode", "")
    note = ("Shares are Peakfuel's slots among the top 8 results of each search, weighted by how often each keyword is searched. "
            "Searches that were not measured are left out, never counted as zero.")
    who = ("Answered by the built-in rule-based assistant (this demo site has no AI model key)."
           if str(mode).startswith("offline") else "Answered by an AI model that wrote the query; every number was checked against the rows."
           if mode == "live" else "")
    out = {"summary": "", "facts": [], "details": ""}
    sql, rows, text = r.get("sql"), r.get("rows"), r.get("text", "")
    if r.get("refused") or r.get("error") or (not rows and not sql):
        if "could not map" in text:
            out["summary"] = ("I can't answer that one yet. Try asking about Peakfuel's visibility for a keyword, city or day, "
                              "for example: how did we do on protein bar this week?")
        elif "outside the data" in text:
            out["summary"] = ("I can't answer that. This data only covers search positions, ads, price and stock for 1-14 Nov 2026.")
        else:
            out["summary"] = text.split("\n")[0]
        return out
    if sql and rows and len(rows[0]) == 3 and "organic_share_pct" in sql:
        org, spo, n = rows[0]
        win = ask.window_of(sql)
        when = _human(win)
        kw = re.search(r"t\.keyword='([^']+)'", sql)
        city = re.search(r"t\.city='([^']+)'", sql)
        scope = " for %s" % kw.group(1) if kw else " across all keywords"
        if city:
            scope += " in %s" % city.group(1)
        period = ("In the week %s" % when) if " to " in win and "all measured" not in win else ("On %s" % when if re.fullmatch(r"[\d-]+", win) else "Over %s" % when)
        extra = ""
        ql = question.lower()
        try:
            import sqlite3
            c = sqlite3.connect("file:%s?mode=ro" % dbpath, uri=True)
            names = [x[0].lower() for x in c.execute("SELECT name FROM stores")]; c.close()
        except Exception:
            names = []
        if any(nm in ql for nm in names) and not city:
            extra = " Note: I could not filter by that store, so this covers all stores."
        if re.search(r"\b(who|compet|took|lose|lost|why|which)\b", ql):
            extra += " I can't break this down by competitor or keyword in chat yet; the page above shows where we lost ground and which ads took slots."
        if not n or org is None:
            out["summary"] = "%s there is no measured data for that%s, so I can't give a number." % (period, scope)
        else:
            out["summary"] = ("%s, Peakfuel got %s%% of organic first-screen slots%s, and %s%% from ads. Based on %d measured searches.%s"
                              % (period, _num(org), scope, _num(spo), n, extra))
            out["cards"] = [[_num(org) + "%", "organic share"], [_num(spo) + "%", "from ads"], [str(n), "searches measured"]]
        out["details"] = note + "\n\n" + who + ("\n\nQuery used:\n" + sql if sql else "")
        return out
    if rows and len(rows[0]) == 5 and "out_since" in text:
        out["summary"] = ("%d Peakfuel product listing%s out of stock for several days in a row (as of 14 Nov 2026)."
                          % (len(rows), " is" if len(rows) == 1 else "s are"))
        out["facts"] = [["%s, %s" % (x[0], x[1]), "out since %s, best position %s" % (x[2], x[4])] for x in rows[:10]]
        out["details"] = who + "\n\nOut of stock here means out of stock in at least 3 of the last 4 times the product was seen. The list covers all cities and keywords; the question's filters are not applied."
        return out
    first = text.split("\n\n")[0] if text else "Done."
    out["summary"] = first
    out["details"] = who + ("\n\nQuery used:\n" + sql if sql else "")
    return out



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
.k{display:inline-block;margin:8px 20px 8px 0}.k b{font-size:24px;display:block}#a{width:70%%;font-size:16px;padding:8px}#ab{font-size:16px;padding:8px 18px}table{display:block;max-width:100%%;overflow-x:auto}.out table{display:table}.out,.msg,.trust{overflow-wrap:anywhere}@media(max-width:600px){#a{width:100%%;box-sizing:border-box;margin-bottom:6px}#ab{width:100%%}.k{display:block;margin:8px 0}h1{font-size:18px}}.out{background:#eaf6ea;border:1px solid #8c8;border-radius:10px;padding:14px;margin-top:10px;font-size:15px}.out .sum{font-size:20px;line-height:1.4;margin:0 0 12px}.cards{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 12px}.card{flex:1 1 90px;background:#fff;border:1px solid #bdd;border-radius:10px;padding:10px 12px;text-align:center}.card b{display:block;font-size:30px;line-height:1.1;color:#145}.card span{font-size:13px;color:#456}.out .facts{margin:4px 0 8px}.out th{background:#f4fbf4;font-weight:600}.out summary{cursor:pointer;color:#357}.out pre{white-space:pre-wrap;font-size:12px;margin:6px 0 0}.out[hidden]{display:none}</style>
<h1>Peakfuel: search visibility, %(day)s (latest measured day)</h1>
<div class=msg>%(msg)s</div>
<form id=askf onsubmit="return go(event)"><h2 style="margin:12px 0 4px">Ask a question about this data</h2>
<input id=a placeholder="Type a question, e.g. how did we do on protein bar this week?" autocomplete=off> <button id=ab type=submit>Ask</button>
<div id=out class=out hidden></div></form>
<script>async function go(ev){ev.preventDefault();const o=document.getElementById('out'),b=document.getElementById('ab'),q=document.getElementById('a').value.trim();
const clear=()=>{while(o.firstChild)o.removeChild(o.firstChild)};const add=(t,c,txt)=>{const e=document.createElement(t);if(c)e.className=c;if(txt!==undefined)e.textContent=txt;o.appendChild(e);return e};
o.hidden=false;clear();
if(!q){add('p','sum','Type a question first, then press Ask.');return false}
add('p','sum','Working on it...');b.disabled=true;
try{const r=await fetch('/ask',{method:'POST',body:q});const j=await r.json();clear();
add('p','sum',j.summary||j.text||'No answer.');
if(j.cards&&j.cards.length){const cs=add('div','cards');j.cards.forEach(c=>{const d=document.createElement('div');d.className='card';const b=document.createElement('b');b.textContent=c[0];const l=document.createElement('span');l.textContent=c[1];d.appendChild(b);d.appendChild(l);cs.appendChild(d)})}
if(j.facts&&j.facts.length){const t=add('table','facts');j.facts.forEach(f=>{const tr=document.createElement('tr');['th','td'].forEach((k,i)=>{const c=document.createElement(k);c.textContent=f[i];tr.appendChild(c)});t.appendChild(tr)})}
if(j.details){const d=add('details'),s=document.createElement('summary');s.textContent='Show details';d.appendChild(s);const p=document.createElement('pre');p.textContent=j.details;d.appendChild(p)}}
catch(e){clear();add('p','sum','Sorry, that did not work: '+e)}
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
            r = answer_view(q, dbpath_)
            self.reply(200, json.dumps(r), "application/json")
    print("Peakfuel page on http://127.0.0.1:%d" % port, flush=True)
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="peakfuel.db"); ap.add_argument("--port", type=int, default=8080)
    a = ap.parse_args()
    serve(a.db, a.port)
