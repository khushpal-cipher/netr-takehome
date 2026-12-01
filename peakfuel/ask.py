"""Ask-box. The model only WRITES SQL; the answer text is built from the rows that SQL returns.

Safety: read-only SQLite connection + authorizer allowing SELECT on four views/tables only, row cap, no model access to raw files.
Provider by env: ASK_PROVIDER=anthropic|openai|groq|gemini|nvidia (each with its own key variable, optional ASK_BASE_URL); model ASK_MODEL (required for live mode: we do not guess a model id). With no key the box runs an offline rule-based router so the
page, tests and eval still run; it says which mode answered. Every number in a live answer is checked against the rows.
"""
import json, os, re, sqlite3, time, urllib.error, urllib.request

ALLOWED = {"snapshots", "top8", "keywords", "stores"}
SCHEMA = """Tables (SQLite, read only):
snapshots(store_id, store, city, keyword, monthly_searches, day 'YYYY-MM-DD', total, level)  -- one row per MEASURED store x keyword x day; total = number of results (0 = no results); level full|top8
top8(store_id, store, city, keyword, monthly_searches, day, position 1-8, product_id, title, brand, price, mrp, in_stock 0/1, sponsored 0/1, is_peakfuel 0/1)  -- first-screen slots of measured snapshots
keywords(keyword, monthly_searches)   stores(store_id, name, city)
Data covers 2026-11-01..2026-11-14. Unmeasured searches have NO rows (never treat missing as zero).
Definitions: slots = min(8,total) per snapshot (exclude total=0). organic share = Peakfuel organic slots/slots; sponsored share = Peakfuel sponsored slots/slots; report them separately, never add. Weighted share = sum(monthly_searches*share)/sum(monthly_searches).
'this week' / 'yesterday' are relative to the latest measured day, 2026-11-14, not today. 'this week' = 2026-11-08..2026-11-14."""


def ro(dbpath):
    con = sqlite3.connect("file:%s?mode=ro" % os.path.abspath(dbpath), uri=True)
    con.row_factory = sqlite3.Row

    def auth(action, a1, a2, db, src):
        if action == 21:  # SQLITE_SELECT
            return sqlite3.SQLITE_OK
        if action == 20:  # SQLITE_READ
            return sqlite3.SQLITE_OK if (a1 in ALLOWED or src in ALLOWED) else sqlite3.SQLITE_DENY
        if action == 31:  # SQLITE_FUNCTION
            return sqlite3.SQLITE_OK
        return sqlite3.SQLITE_DENY
    con.set_authorizer(auth)
    return con


def run_sql(dbpath, sql, cap=60):
    s = sql.strip().rstrip(";")
    if not re.match(r"(?is)^(select|with)\b", s) or ";" in s:
        raise ValueError("only a single SELECT is allowed")
    con = ro(dbpath)
    try:
        cur = con.execute("SELECT * FROM (%s) LIMIT %d" % (s, cap))
        cols = [c[0] for c in cur.description]
        return cols, [list(r) for r in cur.fetchall()]
    finally:
        con.close()


# ---------------------------------------------------------------- offline router
OUT_OF_SCOPE = re.compile(r"\b(revenue|sales|profit|margin|conversion|forecast|predict|zepto|blinkit|instamart)\b|tomorrow|next (week|month|day)|will (our|we|it|the)\b|stock price|competitor.*price", re.I)
WINDOW_ALL = "2026-11-01 to 2026-11-14 (all measured days)"


MON = r"(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)"


def date_problem(ql):
    """True if the question names a date outside 1-14 Nov 2026: ISO dates, '20 november', 'nov 20', or any other month name."""
    for y, m, d in re.findall(r"\b(\d{4})-(\d{2})-(\d{2})\b", ql):
        if (y, m) != ("2026", "11") or not 1 <= int(d) <= 14:
            return True
    for d, mon in re.findall(r"\b(\d{1,2})(?:st|nd|rd|th)?\s+(?:of\s+)?" + MON + r"\b", ql):
        if not (mon.startswith("nov") and 1 <= int(d) <= 14):
            return True
    for mon, d in re.findall(r"\b" + MON + r"\s+(\d{1,2})\b", ql):
        if not (mon.startswith("nov") and 1 <= int(d) <= 14):
            return True
    named = [m for m in re.findall(r"\b" + MON + r"\b", re.sub(r"\bmay (i|we|you)\b", "", ql))]
    return any(not m.startswith("nov") for m in named)


def offline_sql(q, dbpath):
    ql = q.lower()
    if OUT_OF_SCOPE.search(ql):
        return None, "That is outside the data: I only have search positions, sponsored flags, price and stock per store, keyword and day (1-14 Nov 2026)."
    con = sqlite3.connect(dbpath)
    kws = [r[0] for r in con.execute("SELECT keyword FROM keywords")]
    kw = next((k for k in sorted(kws, key=len, reverse=True) if re.search(r"\b" + re.escape(k) + r"s?\b", ql)), None)
    where = []
    if kw:
        where.append("keyword='%s'" % kw)
    m = re.search(r"2026-11-(\d\d)", ql) or re.search(r"\b(\d{1,2})(?:st|nd|rd|th)?\s+nov", ql) or re.search(r"\bnov[a-z]*\s+(\d{1,2})\b", ql)
    if "yesterday" in ql or "latest" in ql or "today" in ql:
        where.append("day='2026-11-14'")
    elif "this week" in ql or "last 7" in ql or "past week" in ql:
        where.append("day BETWEEN '2026-11-08' AND '2026-11-14'")
    elif m:
        where.append("day='2026-11-%02d'" % int(m.group(1)))
    if date_problem(ql):
        return None, "No data for that date: the data covers 2026-11-01 to 2026-11-14."
    city = next((c for c in ("bengaluru", "pune") if c in ql), None)
    if city:
        where.append("city='%s'" % city.title())
    w = (" AND " + " AND ".join(where)) if where else ""
    if re.search(r"\b(out of stock|stock|stocks|in stock)\b", ql):
        return "STOCK", None
    if re.search(r"\b(who|competitors?|brands?)\b", ql) and re.search(r"\b(sponsor\w*|ads?|advertis\w*)\b", ql):
        return ("SELECT brand, sum(sponsored) AS sponsored_slots, sum(1-sponsored) AS organic_slots FROM top8 WHERE brand!='Peakfuel'%s GROUP BY brand ORDER BY sponsored_slots DESC" % w), None
    if re.search(r"visib|\bshare\b|how did we do|how are we|perform|\brank|\bslots?\b", ql):
        inner = ("SELECT t.store_id, t.keyword, t.monthly_searches AS w, t.day, "
                 "sum(CASE WHEN t.is_peakfuel AND t.sponsored=0 THEN 1.0 ELSE 0 END)/min(8,s.total) AS org, "
                 "sum(CASE WHEN t.is_peakfuel AND t.sponsored=1 THEN 1.0 ELSE 0 END)/min(8,s.total) AS spo "
                 "FROM top8 t JOIN snapshots s ON s.store_id=t.store_id AND s.keyword=t.keyword AND s.day=t.day WHERE s.total>0%s "
                 "GROUP BY t.store_id, t.keyword, t.day" % w.replace("keyword=", "t.keyword=").replace("day", "t.day").replace("city=", "t.city=").replace(" AND t.t.", " AND t."))
        return ("SELECT round(100.0*sum(w*org)/sum(w),1) AS organic_share_pct, round(100.0*sum(w*spo)/sum(w),1) AS sponsored_share_pct, count(*) AS measured_snapshots FROM (%s)" % inner), None
    return None, "I could not map that question offline. Set ANTHROPIC_API_KEY to enable the full assistant."


def window_of(sql):
    m = re.search(r"day BETWEEN '([\d-]+)' AND '([\d-]+)'", sql or "")
    if m:
        return "%s to %s" % m.groups()
    m = re.search(r"day='([\d-]+)'", sql or "")
    return m.group(1) if m else WINDOW_ALL


def stock_answer(dbpath):
    """Same rule as the page: persistent out-of-stock only, so random one-off flips are not reported."""
    from . import db, metrics
    con = db.connect(dbpath)
    try:
        rows = metrics.stock_alerts(con, "2026-11-14")
    finally:
        con.close()
    cols = ["product", "store", "out_since", "out_sightings", "best_position"]
    return cols, [[r["title"], r["store"], r["since"], r["out_sightings"], r["best_position"]] for r in rows]


def stock_filtered(ql, dbpath):
    """True if a stock question names a city, keyword or day: the stock list is all stores and one date, so we refuse instead of
    answering a different question."""
    con = sqlite3.connect(dbpath)
    try:
        kws = [r[0] for r in con.execute("SELECT keyword FROM keywords")]
    finally:
        con.close()
    return bool(re.search(r"\b(bengaluru|bangalore|pune|yesterday|week|2026-11-\d\d|nov\w*\s+\d+|\d+\s*nov\w*)\b", ql)) or any(re.search(r"\b" + re.escape(k) + r"s?\b", ql) for k in kws)


STOCK_REFUSAL = "I can only list persistent out-of-stock Peakfuel products for all stores as of 2026-11-14. I cannot filter that list by city, keyword or day, so ask it without those."
DATE_REFUSAL = "No data for that date: the data covers 2026-11-01 to 2026-11-14."


def fmt(cols, rows):
    if not rows:
        return "No measured data matches. (Unmeasured days are not treated as zero.)"
    return "\n".join(" | ".join(str(c) for c in cols) if i < 0 else " | ".join("" if v is None else str(v) for v in r) for i, r in [(-1, cols)] + list(enumerate(rows)))


# ---------------------------------------------------------------- live model
# name -> (key env var, default OpenAI-compatible base URL). "openai" also covers any other compatible endpoint via ASK_BASE_URL.
PROVIDERS = {
    "openai": ("OPENAI_API_KEY", "https://api.openai.com/v1"),
    "groq": ("GROQ_API_KEY", "https://api.groq.com/openai/v1"),
    "gemini": ("GEMINI_API_KEY", "https://generativelanguage.googleapis.com/v1beta/openai"),
    "nvidia": ("NVIDIA_API_KEY", "https://integrate.api.nvidia.com/v1"),
}


def key_env():
    prov = os.environ.get("ASK_PROVIDER", "anthropic")
    if prov == "anthropic":
        return "ANTHROPIC_API_KEY"
    if prov not in PROVIDERS:
        raise SystemExit("Unknown ASK_PROVIDER %r. Use one of: anthropic, %s." % (prov, ", ".join(PROVIDERS)))
    return PROVIDERS[prov][0]


def llm(system, user, max_tokens=2000):
    """Provider via env. ASK_PROVIDER = anthropic (default) | openai | groq | gemini | nvidia. The key comes from the provider's own
    variable (ANTHROPIC_API_KEY, OPENAI_API_KEY, GROQ_API_KEY, GEMINI_API_KEY, NVIDIA_API_KEY); ASK_BASE_URL overrides the endpoint.
    Model: ASK_MODEL (required, never guessed)."""
    prov = os.environ.get("ASK_PROVIDER", "anthropic")
    model = os.environ.get("ASK_MODEL")
    if prov in PROVIDERS:
        base = os.environ.get("ASK_BASE_URL", PROVIDERS[prov][1]).rstrip("/")
        body = json.dumps({"model": model, "max_tokens": max_tokens, "temperature": 0,
                           "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}).encode()
        req = urllib.request.Request(base + "/chat/completions", body, {
            "Authorization": "Bearer " + os.environ[key_env()], "content-type": "application/json", "User-Agent": "peakfuel-askbox/1.0"})
        for attempt in range(4):   # free tiers rate-limit hard: wait as told and retry
            try:
                with urllib.request.urlopen(req, timeout=60) as r:
                    return json.loads(r.read())["choices"][0]["message"]["content"]
            except urllib.error.HTTPError as e:
                if e.code not in (429, 503) or attempt == 3:
                    raise
                try:
                    wait = float(e.headers.get("retry-after") or 0)
                except ValueError:   # an HTTP date, not seconds
                    wait = 0
                time.sleep(min(30, wait or 5 * (attempt + 1)))
    body = json.dumps({"model": model, "max_tokens": max_tokens, "temperature": 0, "system": system,
                       "messages": [{"role": "user", "content": user}]}).encode()
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", body, {
        "x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01", "content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())["content"][0]["text"]


def offline_label():
    if os.environ.get(key_env()) and not os.environ.get("ASK_MODEL"):
        return "offline (key found but ASK_MODEL is not set: rule-based router)"
    return "offline (no API key: rule-based router)"


def have_key():
    return bool(os.environ.get("ASK_MODEL")) and bool(os.environ.get(key_env()))


def numbers_ok(text, cols, rows):
    """Every number in the answer must appear in the returned rows (allowing rounding to 1 decimal / percent form)."""
    have = set()
    for r in rows:
        for v in r:
            if isinstance(v, (int, float)):
                have |= {str(round(v, 1)).rstrip("0").rstrip("."), str(round(v)), str(round(v, 2)), str(v)}
                have |= {str(round(v * 100, 1)).rstrip("0").rstrip("."), str(round(v * 100))}
            elif isinstance(v, str):
                have |= set(re.findall(r"\d+(?:\.\d+)?", v))
    for n in re.findall(r"\d+(?:\.\d+)?", text):
        if n.rstrip("0").rstrip(".") not in have and n not in have and n not in ("2026", "11", "14", "8", "1", "7"):
            return False
    return True


def answer(question, dbpath):
    question = question.strip()[:500]
    if not question:
        return {"text": "Ask a question about Peakfuel's search visibility.", "mode": "none"}
    ql0 = question.lower()
    if OUT_OF_SCOPE.search(ql0):   # refusals are decided in code first, in live mode too
        return {"text": "That is outside the data: I only have search positions, sponsored flags, price and stock per store, keyword and day (1-14 Nov 2026).", "mode": "refused in code", "refused": True}
    if date_problem(ql0):   # decided in code, live mode too
        return {"text": DATE_REFUSAL, "mode": "refused in code", "refused": True}
    if have_key() and re.search(r"\b(out of stock|stock|in stock)\b", ql0):
        if stock_filtered(ql0, dbpath):
            return {"text": STOCK_REFUSAL, "mode": "refused in code", "refused": True}
        cols, rows = stock_answer(dbpath)   # one definition of "out of stock" everywhere
        return {"text": "Persistent out-of-stock Peakfuel products as of 2026-11-14 (the whole list: all cities and keywords, the question's filters are not applied):\n" + fmt(cols, rows), "rows": rows, "mode": "live (stock rule applied in code)"}
    if have_key():
        try:
            out = llm(SCHEMA + '\nReply with ONLY JSON: {"refuse": false, "sql": "<one SELECT>"} or {"refuse": true, "reason": "<why this data cannot answer it>"}. '
                      "Refuse questions about revenue, sales, forecasts, other platforms, or dates outside the data. For visibility or performance questions, compute the monthly_searches-weighted Peakfuel shares exactly as defined (slots = min(8,total), total>0, only the days asked) and return the columns organic_share_pct and sponsored_share_pct (percent, 1 decimal) first, then measured_searches (count of snapshots used). Do not return raw slot counts as the answer. Add LIMIT.", question)
            j = json.loads(re.search(r"\{.*\}", out, re.S).group(0))
            if j.get("refuse"):
                return {"text": j.get("reason", "Outside the data."), "mode": "live", "refused": True}
            cols, rows = run_sql(dbpath, j["sql"])
            text = llm("Answer the brand manager in 2-4 plain sentences using ONLY the rows given. Quote numbers exactly as they appear. "
                       "Say organic and sponsored separately. If rows are empty, say it was not measured.",
                       "Question: %s\nSQL rows (columns %s):\n%s" % (question, cols, json.dumps(rows)))
            ok = numbers_ok(text, cols, rows)
            return {"text": text if ok else fmt(cols, rows), "sql": j["sql"], "rows": rows, "mode": "live", "numbers_checked": ok}
        except Exception as e:
            return {"text": "The assistant could not answer safely (%s)." % type(e).__name__, "mode": "live", "error": True}
    sql, refusal = offline_sql(question, dbpath)
    if sql is None:
        return {"text": refusal, "mode": "offline", "refused": True}
    if sql == "STOCK":
        if stock_filtered(question.lower(), dbpath):
            return {"text": STOCK_REFUSAL, "mode": "refused in code", "refused": True}
        cols, rows = stock_answer(dbpath)
        return {"text": "Persistent out-of-stock Peakfuel products as of 2026-11-14 (out in at least 3 of their last 4 sightings; the whole list, all cities and keywords, the question's filters are not applied):\n" + fmt(cols, rows),
                "rows": rows, "mode": offline_label()}
    cols, rows = run_sql(dbpath, sql)
    return {"text": "Window: %s\n%s" % (window_of(sql), fmt(cols, rows)), "sql": sql, "rows": rows, "mode": offline_label()}
