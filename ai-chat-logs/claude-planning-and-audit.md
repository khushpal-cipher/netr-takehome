# Claude chat log: planning and audit (exported text of https://claude.ai/chat/f9076ad2-6b5b-4420-8598-ed4ddf18613f, taken 1 Dec 2026)
Prompts are verbatim; the long pasted blocks are the brief and our source files.

Note: one email address of the recruiter was redacted in this export; nothing else was changed.
Claude

Claude
Navigation

New
Ctrl
+
Shift
+
O

Search
Ctrl
+
K

Projects

Artifacts


Plugins
Pinned



Drag to pin
Recents


Netr Founding Engineer take-home plan

Flocta AI router demo

Beginner programming lessons style

Making a cold email sound natural

Client call prep for AI build

Device-blocking habit enforcer

Newest document available to open — press Tab until focus enters the card, Escape to return.
Video prompt and MCQs from PDFs

Newest document available to open — press Tab until focus enters the card, Escape to return.
Interview coding questions

Claude Code API key setup

Claude learning plan

Connecting Notion workspace integration

Maintaining friendships requires daily effort

YouTube and Instagram content strategy guide

Portfolio website color scheme

CSS positioning and transform project ideas

View all
K
khushpal
·
Free


Netr Founding Engineer take-home plan

Free plan
Upgrade



Share

Use the up and down arrow keys to move between messages.

Load earlier messages
You said: Here is the COMPLETE, verbatim take-home from Netr, and the files that came with it.

Here is the COMPLETE, verbatim take-home from Netr, and the files that came with it. Treat it as the requirements. First list every explicit requirement as a numbered checklist (quote Jai's words, do not paraphrase), flag ambiguities, then revise your earlier plan so every requirement maps to a deliverable. Later I will send you our finished work and you will audit it line by line against this checklist.

=== BRIEF (Google Doc) ===
﻿Netr — Founding Engineer take-home
You have 4 days. Use any AI tools you like, and send us the chat logs along with your work.
Part 1: Get the data
Pick any one brand on Zepto. Write code that collects Zepto's search results for the 3 Bengaluru addresses and 10 keywords below, and give us the data in the format under "Send us". Don't just drive a real browser. Find the endpoints the platform itself calls, and call them directly. It has to be your code pulling the data, not copied by hand. Use any account and as many requests as you need.

Addresses:

Koramangala 5th Block, 560095
Whitefield (ITPL Main Road), 560066
Yelahanka New Town, 560064

Keywords: protein bar, peanut butter, greek yogurt, cold coffee, energy drink, dark chocolate, muesli, ice cream, chips, paneer

Send us:

A CSV with these columns: locality, keyword, position, product, brand, sponsored (yes/no), price, in stock, units available (if you can find them), store_id, crawled_at.
Your code, plus a few of the raw responses you saved.
Half a page on how you got the data, and how you checked it is right.

Plus points: build it the way you'd run a real crawl every day. In your half page, tell us what you ran into and what you did about it, for example rate limits and retries, logins and sessions, bot checks, and setting the delivery location. Also tell us what you couldn't get, and why.
Part 2: Build the pipeline, end to end
In this folder is quickshelf_mock.py, a fake quick-commerce platform that runs on your laptop (python quickshelf_mock.py, Python 3.10+, no installs). It serves 14 days of search results and stock for a set of stores and keywords. Its API is described in QUICKSHELF_API.md. It misbehaves the way real platforms do.

Build what Peakfuel's brand manager needs, each piece feeding the next:

Crawler. Get all the data. If we stop it halfway and start it again, it must carry on from where it stopped.
Storage. Put the crawl somewhere the rest of your system reads from. Your choice of what and how.
Checks. Before anything is shown, decide whether the data can be trusted, and say what was and wasn't measured.
The page. A brand manager opens this every morning. Build the one page they need.
Ask-box. An AI chat assistant on the page. The brand manager types questions in plain English, like "how did we do on protein bar this week?", and it answers from your data. Show us how you know its answers are right.

How you build each piece is up to you. We care as much about the choices you make, and why, as about the code.

Any stack, any AI model. Read the model key from an environment variable so we can run it with ours.
What to send
* The Part 1 CSV, code and half-page.
* A repo or zip for Part 2 that runs with the commands in your README.
* A README covering: how to run it; the main choices you made and why; what you chose to leave out; what you'd change to run this every night for 40 stores × 150 keywords × 4 times a day; and where you disagreed with the AI's code.
* Your AI chat logs.

Reply to the email with a link (GitHub, or a Drive zip shared with [recruiter email redacted]).
What happens next
We run your code, kill and restart your crawler, and ask your ask-box our own questions. Shortlisted candidates get a 30-minute call with Jai, including a short live build on screen share.

=== BACKGROUND.md ===
# Background: how a quick-commerce brand reads this data

You don't need to know our industry to do this take-home. This page gives you enough to make good choices.

## The setup
- Apps like Blinkit, Zepto and Instamart deliver in 10–20 minutes from small **dark stores**. Each store serves a few kilometres around it, so what a shopper sees depends on where they are. Two stores in the same city can show different results and different stock.
- Most sales start with a **search**. A shopper types "protein bar", scrolls a little, and adds something to the cart. Products the shopper never sees almost never get bought.

## What a brand manager cares about
- **Being seen on the first screen.** On QuickShelf, that's positions 1–8. Position 20 is worth close to nothing.
- **Owned vs rented visibility.** Some slots are **sponsored** (paid ads) and the rest are **organic** (earned). A brand that shows up only through ads loses its visibility the day the budget stops. Keep the two apart; a single combined number hides the difference.
- **Big searches matter more.** "protein bar" might get 90,000 searches a month and "matcha powder" a few hundred. Losing the top spot on the big one is far worse. Any number that summarises across keywords, stores or cities should reflect that.
- **Being in stock.** If a product is out of stock at a store, it can't sell there, whatever its rank. When sales or visibility drop, check stock before blaming competition.
- **Competitors.** Who took my slots, on which searches, where, and since when?

## The questions they ask every morning
- How visible were we yesterday, and is it going up or down?
- Where did we lose ground: which keywords, which stores?
- Is that because of a competitor, our ads, or stock?
- Is anything out of stock that shouldn't be?

## How they want numbers
- Trends and shares are more useful than exact counts.
- A number they can't trust is worse than no number. If something wasn't measured, say so. Never show it as zero.
- One clear message beats ten charts. They have 30 seconds.

=== QUICKSHELF_API.md ===
# QuickShelf API

QuickShelf is a fake quick-commerce platform. Start it with python quickshelf_mock.py (default http://127.0.0.1:8765). All data is synthetic.

It simulates 14 days of search results, **2026-11-01 to 2026-11-14**, for a set of stores in two cities. You ask for a past day with the day parameter.

The brand you are building for is **Peakfuel**. New to quick commerce? BACKGROUND.md explains how our clients think about this data.

## Endpoints

### GET /v1/stores

{"stores": [{"store_id": "S01", "name": "Koramangala", "city": "Bengaluru", "lat": 12.9352, "lng": 77.6245}, ...]}

### GET /v1/keywords
Keywords to track, with monthly search volume.

{"keywords": [{"keyword": "protein bar", "monthly_searches": 92000}, ...]}

### GET /v1/search?store=S01&keyword=protein%20bar&day=2026-11-05&page=1
One page (up to 8 results) of what a shopper at that store saw when searching that keyword on that day.

{
  "store_id": "S01", "keyword": "protein bar", "day": "2026-11-05",
  "page": 1, "total": 20, "has_next": true,
  "results": [
    {"position": 1, "product_id": "P014", "title": "...", "brand": "Cocobloom",
     "price": 85, "mrp": 95, "in_stock": true, "sponsored": true},
    ...
  ]
}
total is the number of results across all pages for that search. It is always present on a valid response.
position is the slot on screen (1 = top), counting sponsored and organic results together.
A search can legitimately have no results (total: 0).
Pages run 1 to 3 at most.

### GET /health
Server status and request counters. Not rate limited.

## Behaviour
- The server is rate limited. Over the limit it returns 429 with a Retry-After header (seconds).
- Like any real platform, it sometimes fails, and not always loudly. Your crawler and your data checks should assume that.

=== quickshelf_mock.py ===
#!/usr/bin/env python3
"""QuickShelf: a fake quick-commerce platform for the Netr take-home.

Run:  python quickshelf_mock.py            (serves http://127.0.0.1:8765)
      python quickshelf_mock.py --port 9000

Python 3.10+, standard library only. Everything here is synthetic.
The API is described in QUICKSHELF_API.md. The server behaves like a real
platform, which means it does not always behave well.
"""
import argparse, json, random, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

PAGE_SIZE = 8
PAGES = 3
DAYS = ["2026-11-%02d" % d for d in range(1, 15)]

def _cfg():
    import base64, zlib
    return json.loads(zlib.decompress(base64.b64decode(_BLOB)))

_BLOB = "eJx1U01vozAQ/SsW5wTZgDH02FO7W61WrbQ9VFE0FCeg8lUDjVDV/77M2LRRSm+2572ZNzPP716vde5dMe+13wY8iLdvwtswrx9ao/v5/enJe+D09Ls1UENzhArweq3xOJpxvojAT0MZbJhSfhxEcrdhSAsQd/Nwz+5gasdhjSVEbFmRihwrRNxtk5cGGjiCWaOpJHI0njhahLjHohz0odRVvsaK04RYahEoEfULpp8LBZIYMg2XOjE1pbMMqm+E0OehTBxDOYK66IcJzg8Du1+VuNJYYoc/FGYkyt+x0YhOfMkVokM/4WqpliLkXzkviv1ZmjpjxColRiqi0DIEJx3Q6EustFCVxE6KIB/cQA5d/y0zT1zmQKYOTvt/hBe41J26zPFuRnpQlYBWe6dhzVZED3ygCav2RHerMYN8n8OEL+RUIba2XQx8GXbxq/Ofc4ZbNu4Pa3ZjX+wPpq3Ps9n+KPRcDlTofD828nKyVTrTDrpsWGYnoef5HSe6febP5o3T37o2cGoQVWjT7oep0/h6kYFi+E2uvvyMqndLbF2urjuSOn/UGobnAljXnvKzZdKM6/aNvnkzVtXHf5iXDH4="
_C = _cfg()
SEED = _C["seed"]
ALIAS = _C["alias"]
STORES = [tuple(s) for s in _C["stores"]]

KEYWORDS = {  # keyword -> monthly searches
    "protein bar": 92000, "peanut butter": 71000, "oats": 64000, "muesli": 38000,
    "whey protein": 33000, "dark chocolate": 29000, "granola": 18000, "energy bar": 16000,
    "protein cookies": 9000, "trail mix": 7000, "protein shake": 6500, "matcha powder": 2400,
}
BRANDS = ["Peakfuel", "Brawn", "Nutrova", "Grainly", "Cocobloom", "FitFolk"]
CAT = {  # keyword -> product types that match it
    "protein bar": ["protein bar"], "energy bar": ["protein bar", "energy bar"],
    "protein cookies": ["cookie"], "peanut butter": ["peanut butter"], "oats": ["oats"],
    "muesli": ["muesli", "granola"], "granola": ["granola", "muesli"], "whey protein": ["whey"],
    "protein shake": ["shake", "whey"], "dark chocolate": ["chocolate"], "trail mix": ["trail mix"],
    "matcha powder": ["matcha"],
}
TYPES = {"protein bar": (60, 120), "energy bar": (40, 90), "cookie": (50, 110), "peanut butter": (180, 420),
         "oats": (90, 260), "muesli": (220, 480), "granola": (240, 520), "whey": (1400, 3200),
         "shake": (60, 140), "chocolate": (90, 320), "trail mix": (150, 380), "matcha": (450, 900)}

def _products():
    r = random.Random(SEED + "|catalogue")
    out, n = [], 0
    for t, (lo, hi) in TYPES.items():
        for b in BRANDS:
            if t == "matcha" and b not in ("Cocobloom", "FitFolk"):
                continue
            for v in range(4 if b in ("Peakfuel", "Brawn") else 3):
                n += 1
                flav = r.choice(["Chocolate", "Almond", "Classic", "Berry", "Coffee", "Honey", "Unsweetened"])
                mrp = r.randrange(lo, hi, 5)
                out.append({"product_id": "P%03d" % n, "brand": b, "type": t,
                            "title": "%s %s %s %s" % (b, flav, t.title(), ["Small", "Regular", "Large", "Family"][v]), "mrp": mrp,
                            "base": r.random() + (0.35 if b == "Peakfuel" else 0) + (0.2 if b == "Brawn" else 0)})
    return out

PRODUCTS = _products()
HERO = next(p for p in PRODUCTS if p["brand"] == "Peakfuel" and p["type"] == _C["hero_type"])

def serp(store, keyword, day):
    """Ground truth: the full ranked list (all pages) for one store x keyword x day."""
    store = ALIAS.get(store, store)
    city = next(s[2] for s in STORES if s[0] == store)
    if [keyword, city] in _C["empty"]:
        return []
    r = random.Random("%s|%s|%s|%s" % (SEED, store, keyword, day))
    pool = [p for p in PRODUCTS if p["type"] in CAT[keyword]]
    scored = sorted(pool, key=lambda p: -(p["base"] + r.random() * 0.6))
    organic = scored[: PAGE_SIZE * PAGES]
    push = day >= _C["push_from"] and city == _C["push_city"] and keyword in _C["push_kws"]
    spons_brands = [_C["push_brand"]] * 2 if push else [r.choice(BRANDS[1:]), r.choice(BRANDS)]
    ads = []
    for b in spons_brands:
        cands = [p for p in pool if p["brand"] == b and p not in ads] or [p for p in pool if p not in ads]
        ads.append(r.choice(cands))
    if push:
        rank = {p["product_id"]: i for i, p in enumerate(organic)}
        organic.sort(key=lambda p: rank[p["product_id"]] / 10 + (p["brand"] == "Peakfuel") * 0.5 - (p["brand"] == _C["push_brand"]) * 0.5)
    rows, organic_iter = [], iter([p for p in organic if p not in ads])
    for pos in range(1, PAGE_SIZE * PAGES + 1):
        sp = pos in (1, 5)
        p = ads[0 if pos == 1 else 1] if sp else next(organic_iter, None)
        if p is None:
            break
        oos = r.random() < 0.08
        if p is HERO and store in _C["hero_out"] and day >= _C["hero_from"]:
            oos = True
        price = p["mrp"] if r.random() < 0.6 else int(p["mrp"] * r.choice([0.85, 0.9, 0.95]))
        rows.append({"position": pos, "product_id": p["product_id"], "title": p["title"], "brand": p["brand"],
                     "price": price, "mrp": p["mrp"], "in_stock": not oos, "sponsored": sp})
    return rows

class Bucket:
    def __init__(self, rate=12.0, burst=12):
        self.rate, self.cap, self.tokens, self.t, self.lock = rate, burst, burst, time.monotonic(), threading.Lock()

    def take(self):
        with self.lock:
            now = time.monotonic()
            self.tokens = min(self.cap, self.tokens + (now - self.t) * self.rate)
            self.t = now
            if self.tokens >= 1:
                self.tokens -= 1
                return True
            return False

BUCKET = Bucket()
CHAOS = random.Random()
STATS = {"requests": 0, "429": 0, "errors": 0}
_LOG = {"500": 0, "502": 0, "soft": 0, "slow": 0, "moved": 0}

class H(BaseHTTPRequestHandler):
    server_version = "QuickShelf/1.0"

    def log_message(self, *a):
        pass

    def send(self, code, body, headers=None):
        b = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        STATS["requests"] += 1
        u = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        if u.path == "/health":
            return self.send(200, {"ok": True, "stats": STATS})
        if not BUCKET.take():
            STATS["429"] += 1
            retry = CHAOS.choice([1, 1, 2, 3])
            return self.send(429, {"error": "rate_limited"}, {"Retry-After": str(retry)})
        if u.path == "/v1/stores":
            return self.send(200, {"stores": [{"store_id": s[0], "name": s[1], "city": s[2], "lat": s[3], "lng": s[4]}
                                              for s in STORES]})
        if u.path == "/v1/keywords":
            return self.send(200, {"keywords": [{"keyword": k, "monthly_searches": v} for k, v in KEYWORDS.items()]})
        if u.path != "/v1/search":
            return self.send(404, {"error": "not_found"})
        store, kw, day = q.get("store"), q.get("keyword"), q.get("day")
        try:
            page = int(q.get("page", "1"))
        except ValueError:
            return self.send(400, {"error": "bad_page"})
        if store not in {s[0] for s in STORES} or kw not in KEYWORDS or day not in DAYS or not 1 <= page <= PAGES:
            return self.send(400, {"error": "bad_request"})
        if store == _C["slow"] and CHAOS.random() < 0.3:
            _LOG["slow"] += 1
            time.sleep(8)
        if day == _C["bad_day"] and store in _C["bad_stores"] and page > 1:
            _LOG["502"] += 1; STATS["errors"] += 1
            return self.send(502, {"error": "upstream_unavailable"})
        if CHAOS.random() < 0.03:
            _LOG["500"] += 1; STATS["errors"] += 1
            return self.send(500, {"error": "internal"})
        if CHAOS.random() < 0.04:
            _LOG["soft"] += 1
            return self.send(200, {"store_id": store, "keyword": kw, "day": day, "page": page,
                                   "has_next": False, "results": []})
        mv = _C.get("moved") or {}
        if mv and day == mv["day"] and store in mv["stores"]:
            _LOG["moved"] += 1
            store = mv["to"]
        rows = serp(store, kw, day)
        chunk = rows[(page - 1) * PAGE_SIZE: page * PAGE_SIZE]
        return self.send(200, {"store_id": store, "keyword": kw, "day": day, "page": page, "total": len(rows),
                               "has_next": page * PAGE_SIZE < len(rows), "results": chunk})

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    a = ap.parse_args()
    print("QuickShelf on http://127.0.0.1:%d  (Ctrl+C to stop)" % a.port)
    ThreadingHTTPServer(("127.0.0.1", a.port), H).serve_forever()

if __name__ == "__main__":
    main()

Message collapsed
Show more
Load later messages
Claude responded: Audit of Netr take-home
Planning the prioritized fix list for the audit findings

Planning the prioritized fix list for the audit findings
Audit of Netr take-home

I can’t run anything here, because there is no network and the mock is not in the pack. This is a read-only audit of the files you sent. Line numbers are not in the pack, so I cite file and function names, with the key expression quoted.

Not in the pack, so not audited: peakfuel/web.py (the page), peakfuel/db.py, zepto/crawl.py, zepto/zepto_results.csv, tests/test_resume.py, tests/eval_askbox.py, any unit tests, the raw responses, the full crawl log, and the chat logs. Items that depend on these are marked NOT AUDITED.

Overall: Part 2 has a sound core. Storage, resume, validation, and the read-only idea are good. But several bugs break the brief’s own rules. Unmeasured data is sometimes read as zero, the ask-box answers some easy questions wrongly, and the README says some things the code does not do. Fix the HIGH items before you send. Part 1 is honest, but it has one conduct problem to disclose.

1. Requirement verdicts
#	Requirement	Verdict	Evidence
1	Pick any one brand on Zepto	NOT MET	No brand named in the pack.
2	Code that collects Zepto search results for 3 addresses × 10 keywords	NOT MET	No search results. zepto/crawl.py is not in the pack.
3	Find the endpoints and call them directly	NOT MET (blocked)	No endpoint found. Honest, but see Part 1 issue P1.
4	Your code pulls the data, not copied by hand	NOT MET	No data.
5	Any account, as many requests as needed	NOT USED	Nothing was tried. Not a fail.
6	Built to run as a real daily crawl	PARTLY	HALF_PAGE “How the crawl would run daily” describes it. No scheduler, no run log.
7	CSV columns	PARTLY	Headers only, per your note. File not in pack, so column order is unchecked.
8	Code plus a few raw responses	NOT MET	Only raw/preflight_home.json (homepage headers) is referenced. No search response exists.
9	Half page on how, and how it was checked	PARTLY	Exists. “How checked” is a plan (“Checks we would run”), not a run. It is about 400+ words, which is more than half a page.
10	Half page covers rate limits, logins, sessions, bot checks, location	PARTLY	Bot check: yes. Location: yes, honestly marked untested. Rate limits: not stated as “not hit”. Logins and sessions: not mentioned at all.
11	What couldn’t be got, and why	MET	HALF_PAGE “What we could not get, and why.”
12	Mock runs with python quickshelf_mock.py, no installs	MET	README: stdlib only. Mock not included, so reviewer must copy it in.
13	Each piece feeds the next	MET	crawl → SQLite → views → checks/metrics → web → ask.
14	Crawler resumes after stop	PARTLY	Kill -9 log passes, but only 36 searches and one kill point at 4 s. Ctrl+C is broken (H7). Startup not retried (H6).
15	Storage the rest of the system reads from	MET	pages (raw JSON), results, searches, crawl_events, views. Schema and keys unchecked (db.py missing).
16	Checks before display; say what was and wasn’t measured	PARTLY	Levels full / top8 / not measured exist. But H3, H1, M4 break the labels and coverage.
17	One page a brand manager reads in 30 seconds	NOT AUDITED	web.py missing. Coverage threshold conflicts with headline() (M4).
18	Ask-box answers plain-English questions from the data	PARTLY	Offline router works on tested questions. Live model never run. Two routes wrong (H4, H5).
19	Model key from an environment variable	MET	llm() reads ANTHROPIC_API_KEY or OPENAI_API_KEY. Live path untested.
20	Show how you know answers are right	PARTLY	10 questions (6 + 4). Our plan promised about 30. Offline only (M8).
21	Send Part 1 CSV, code, half page	NOT MET	No rows, code not in pack, half page present.
22	Part 2 runs with README commands	UNVERIFIED	Missing files: web.py, db.py, tests, eval. Check every command before sending.
23	README covers 5 items	PARTLY	Four are solid. “Where we disagreed with the AI’s code” is about the planner’s plans, not the coding agent’s code. Name the specific functions you rejected.
24	AI chat logs	NOT SUPPLIED	Cannot check. Must include.
25	Reply with link, Drive zip shared	NOT CHECKABLE	Not in pack.
26	Chat logs with the work	NOT SUPPLIED	Same as 24.
27	Jai kills and restarts the crawler, then queries	PARTLY	Small-scale test passes. Full run and Ctrl+C behaviour untested.
28	Never show unmeasured as zero	PARTLY (fails in places)	H1, H2, H3, M2.
29	Trends and shares over exact counts	MET	metrics.daily(), 14-day series. Page not audited.
30	One clear message, 30 seconds	NOT AUDITED	web.py missing.
31	Sponsored and organic kept apart	MET	SHARE_SQL returns separate columns, never summed. Ask-box visibility answer does the same.
32	Big searches weigh more	MET	monthly_searches is the weight. Stores weigh equally, stated in README.
33	Out of stock cannot sell, whatever the rank	PARTLY	stock_alerts uses all positions (good). Ask-box OOS route uses single-day top-8 rows (H5).
34	Who took my slots, on which searches, where, since when	PARTLY	competitor_takeover covers sponsored only. since is approximate. Baseline zero-fill (H1).
2. Part 1 issues
P1 (conduct). HALF_PAGE says we sent a request “to its search page”. robots.txt disallows /search. So the probe went to a path the site asks crawlers not to fetch. The half page says we did not bypass the challenge, which is true. But it must also say the search-page request broke the robots rule, and that it will not happen again. Hiding it is worse.
P2. HALF_PAGE says “two plain HTTP requests to https://www.zepto.com/”. “Plain HTTP” and “https” contradict each other. Say which scheme was used. It also says “two ... and one to its search page” but there is one raw file. State how many requests were sent and which file holds each.
P3. No logins or sessions section. Add one line: “not used, not needed, no session was created.”
P4. Shorten to half a page.
3. Bugs and risks in the code
HIGH (wrong numbers, or breaks the brief’s own rules)

H1. Baseline zero-fill in competitor numbers. metrics.competitor_slots and competitor_takeover divide by len(base_days), the number of calendar days. A store-day that was never measured counts as zero competitor slots. A competitor then looks like it grew when the data is simply missing. Fix: divide by measured baseline snapshots, and show coverage.

H2. Coverage denominator comes from measured data. metrics.expected_weight counts stores with SELECT count(DISTINCT store_id) FROM snapshots. A store with no measured data drops out of the denominator, so coverage reads as complete. checks.py does this correctly from the stores table. Fix: use the stores table minus duplicates, times keyword volume. headline() depends on this, so it also needs the fix.

H3. Partial searches are mislabelled, and coverage is overstated. In checks.run_checks, searches_not_measured filters status != 'complete'. So the 55 partial searches are listed as “not measured”. overall_coverage counts full + top8 as measured. With 1961 complete and 55 partial, the total is 2016, so coverage shows 100%. Fix: split “not measured” (no page 1) from “top-8 only”. Show both on the page, and do not count top-8-only as full coverage.

H4. Out-of-window dates are answered, not refused. In ask.offline_sql, the date refusal regex only matches ISO dates and “december”. So “How did we do on protein bar on 20 November?” falls through to a 14-day aggregate with no date stated. Also, a question with no date window answers across all 14 days without saying so. Fix: refuse any date outside 1 to 14 Nov, including “20 November” and “Nov 20”. Always print the window in the answer.

H5. Ask-box stock route ignores the page’s rule. offline_sql for “stock” selects top8 WHERE is_peakfuel=1 AND in_stock=0. That is single-day, top-8 only. It includes the roughly 8% random out-of-stock flips the mock produces. The page uses stock_alerts, which needs 3+ sighting days. The two disagree. Fix: route stock questions to stock_alerts.

H6. Startup has no retry. In crawl.Crawler.run, /v1/stores and /v1/keywords are fetched once, with no status check. A 429 (the mock limits every request) gives a body with no stores key, so body["stores"] raises KeyError and the crawl dies before it starts. Fix: use the same retry path as fetch_page, and check the status.

H7. Ctrl+C does not stop the crawl. run() uses with ThreadPoolExecutor(...) as ex: and ex.map(...). ex.map submits every search up front. On Ctrl+C, the with block calls shutdown(wait=True), which runs every queued search before exiting. The README says “Ctrl+C or kill -9 ... safe”. It is data-safe, but Ctrl+C does not stop promptly. A reviewer will think it hung. Fix: a stop event checked at the start of do_search, or shutdown(cancel_futures=True) on Python 3.9+. Test it.

H8. One bad response kills the whole run. fetch_page raises RuntimeError on HTTP 400. do_search only catches BadResponse, so the error escapes ex.map, and run() stops. save_page also reads r["title"], r["price"], r["mrp"], r["product_id"], and r["brand"] with no check, so a missing field gives an uncaught KeyError. Fix: map 400 to a failed search, and check required fields in validate().

MEDIUM

M1. Silent truncation after page 3. In do_search, the loop stops at page <= 3. If page 3 has has_next true, page becomes 4, the loop ends, err is still None, and status becomes complete. The mock caps results at 24, so this does not trigger here. But the trust rule must hold for any API. Fix: if has_next is still true after page 3, mark the search partial with an error.

M2. Zero-result searches leave the share denominator. SHARE_SQL has WHERE s.total>0. A search where Peakfuel has no results at all drops out, which raises Peakfuel’s weighted share. Example: a keyword with zero results in one city lifts the share. Fix: count those as zero visibility, or state the exclusion on the page.

M3. Stock alert logic does not match the README.

any_in is min(in_stock), so it means “any out”. The name is wrong.
The run loop breaks on the first in-stock sighting. The README says “one-day gaps are noise and are ignored.” The code does not ignore them. A real out-of-stock product with one random in-stock flip (about 8%) loses its alert. That is a missed alert, not a false one.
The gap test uses int(day[-2:]), which fails across months. Not triggered in this data.
Fix: rename the field, allow one in-stock sighting inside a run, and make the README match.

M4. Two coverage thresholds. checks.trustworthy uses 0.9. metrics.headline() defaults to min_coverage=0.8. The README says the page refuses to show numbers under 90%. Pick one, and make the page use the same gate.

M5. Number check is weak. numbers_ok always allows 2026, 11, 14, 8, 1, and 7. It accepts any rounding variant. It does not check which metric, keyword, or day a number belongs to, so swapping organic and sponsored would pass. An answer with no numbers is not checked at all. It catches invented numbers, nothing more. Fix: show the SQL and the result rows next to every live answer, always. Check numbers against the named column only.

M6. Read-only claims are overstated and untested. The README says the ask-box “can read only the views”. ALLOWED also includes keywords and stores. The authorizer’s src in ALLOWED check looks at the trigger name, which means nothing here. The eval never tries a forbidden read. Add negative tests: SELECT * FROM searches, SELECT raw FROM pages, SELECT * FROM sqlite_master, SELECT * FROM pragma_table_info('pages'), and ATTACH. run_sql also never closes its connection.

M7. Model ID needs checking. DEFAULT_MODEL = "claude-sonnet-4-5". The current list I have shows Sonnet 5.5 and Haiku 5.5. Check the ID before the live run. The live path has never run, so this is untested in practice.

M8. The eval is too small and may be overfitted. Ten questions, offline router only. The router was probably written around these same questions. Our plan promised about 30 questions with hand-written SQL, including held-out ones. Run the live path, and report the failures.

M9. Router string matching is fragile. "ad" matches “had”, “already”, “ahead”. "who" matches “whole”. The day→t.day string-replace hack breaks if a keyword contains “day”. A keyword with an apostrophe breaks the SQL. Fix: word boundaries, and parameters instead of string building.

M10. CLI filters go into SQL by string formatting. --day and --store are concatenated into the WHERE clause. Local tool, low risk, but use parameters.

M11. Competitor takeover is narrow. It covers sponsored slots only, so organic takeovers are missing. since is the first day that passes a threshold relative to the baseline, not the day the takeover started.

M12. Small result sets inflate share. The denominator is min(8, total). One Peakfuel slot out of 3 results is 33%. Disclose this on the page, or use 8 for the first-screen share.

M13. Duplicate-store test is narrow. It compares only product_id and sponsored on matching positions. It ignores price and stock. A store flagged “identical” is then dropped from every metric. Show the exclusion on the page.

LOW
L1. Limiter.pause() plus time.sleep(ra) waits twice on every 429.
L2. run_sql never closes its connection.
L3. The kill test is one kill point on 36 searches. Add several kill points, including during a 429 wait.
4. What Jai’s reviewers will criticise
Part 1 has no data and no code in the pack. Honest, but it is the first thing they check. The robots.txt request (P1) must be disclosed.
The ask-box live path was never run, and the eval is 10 questions.
Easy questions get wrong answers. “How did we do on 20 November?” returns a 14-day aggregate (H4). “Anything out of stock?” lists random noise (H5). “This week” is answered without its dates.
Ctrl+C appears to hang (H7). The README says it is safe.
Coverage reads 100% while 55 searches are partial, and the “not measured” list includes them (H3).
README and code disagree on the stock rule (M3), on the views claim (M6), and on the 90% gate (M4).
“Where we disagreed with the AI’s code” points mostly at the planner’s plans. Name the functions you rejected.
Chat logs are not in the pack.
The resume test is small (36 searches, one kill point).
Unverifiable claims in the README: “Whitefield and Jayanagar since 11 Nov” and “one protein bar”. Attach the page output, or cut the claim.
5. Fix order before Wednesday

Must fix (before you send):

H1, H2, H3: baseline zero-fill, coverage denominator, partial labels.
H4, H5: date refusal, and stock routed to stock_alerts.
H6, H7, H8: startup retry, Ctrl+C, and no single bad response killing the run.
M4: one coverage gate, matching the README.
M5: show SQL and rows under every live answer.
README corrections: stock rule, “only the views”, 90% gate, and the disagreement section.
P1, P2, P3: the robots probe, the scheme wording, and the logins line in the Part 1 half page.

Should fix:
8. M1 (page 3 truncation), M2 (disclose or count zero-result searches), M3 (stock rule).
9. M6 negative tests, M7 model ID check, M8 a 30-question live eval.

Nice to have: M9, M10, M11, M12, M13, L1, L2.

Send me these for the next audit: web.py, db.py, zepto/crawl.py, zepto_results.csv, both test files, the full crawl log with its request, 429, and bad-response counts, the eval output, and the chat logs. The full crawl stats matter most. The mock has a moved-store trap, but the crawl reports zero failed searches. Either that trap is off in this config, or it fired and was handled. I need the log to tell which.






6 minutes ago
You said: RE-AUDIT.
RE-AUDIT. We fixed your findings. Check each of H1-H8, M1-M13, L1-L3 and P1-P4: FIXED / NOT FIXED / DIFFERENT CHOICE, with evidence from the code below. Then list anything still wrong or new bugs introduced, strictly. Choices we made on purpose: M2 and M12 kept and disclosed in README; M11 organic takeover left out and disclosed. Also now included: tests and web.py trust line were changed too (not pasted, summarised: the page trust line now shows first-page coverage and full coverage separately and lists top-8-only searches; ask output shows the SQL). Test results: 6 unit tests pass (incl. forbidden-SQL tests: SELECT * FROM searches, pages, results, sqlite_master, pragma_table_info, ATTACH, DELETE, multi-statement, WITH over crawl_events all raise), ask eval 30/30 answerable and 8/8 refusals offline (ground truth in plain Python from raw tables), resume test: three kill -9 at 2s/3s/5s then restart gives identical data hash to an uninterrupted run, Ctrl+C exits in 2.6s with progress saved. Live ask-box still never run (no key), ASK_MODEL is now required so we do not guess a model id.

=== FILE README.md ===
# Netr take-home: Peakfuel pipeline (Part 2) and Zepto attempt (Part 1)

Python 3.10+, standard library only. Nothing to install.

## How to run (Part 2)
```bash
python quickshelf_mock.py &                      # Jai's fake platform (copy it from his folder into this directory; not included here), http://127.0.0.1:8765
python -m peakfuel.crawl --workers 16 --rate 10  # about 12 minutes; safe to kill (Ctrl+C or kill -9) and re-run, it resumes
python -m peakfuel.checks                        # prints the trust report (what was and was not measured)
python -m peakfuel.web --port 8080               # the page + ask-box at http://127.0.0.1:8080
```
Ask-box key: it reads the model key from the environment. `ANTHROPIC_API_KEY` (optional `ASK_MODEL`), or `ASK_PROVIDER=openai` with `OPENAI_API_KEY` (optional `ASK_BASE_URL`, `ASK_MODEL`). With no key it runs an offline rule-based router so everything still works, and the answer says which mode was used.

Tests: `python -m unittest discover -s tests` (units), `python tests/test_resume.py` (kill -9 test, log in `tests/resume_test_log.txt`), `python tests/eval_askbox.py` (ask-box eval).

## What each piece does
1. **Crawler** (`peakfuel/crawl.py`). One search = store x keyword x day, 2,016 of them. State lives only in SQLite. Each page is saved with its result rows in one transaction, so `kill -9` leaves whole pages only. On restart it continues each unfinished search from its next missing page. Handles: 429 (waits `Retry-After`), 500/502, 5 second timeout (the mock stalls 8 s on one store), and quiet failures. A response is kept only if it proves itself: `total` present, same store/keyword/day/page we asked for, result count equals what `total` implies, positions in order, `has_next` agrees with `total`. That catches the empty-200 failures and the store that silently answers as a different store. Tested: kill -9 after 4 s, restart, the data hash equals an uninterrupted run, no duplicate rows.
2. **Storage** (SQLite file). `searches` (job state), `pages` (raw JSON kept), `results`, `crawl_events`. Two views, `snapshots` and `top8`, are the only thing the page and the ask-box read.
3. **Checks** (`peakfuel/checks.py`). Each search is `full`, `top8` (page 1 fine, a later page failed: top-8 numbers are valid, deeper ranks unknown) or not measured. Not measured is excluded, never zero. A search with `total` 0 is a real "no results" (Pune / matcha powder) and is listed separately. Duplicate store detection: S07 has the same coordinates and identical results as S03, so it would double count Indiranagar; it is dropped once, in the views. The page refuses to show numbers if coverage is under 90% (one gate, `checks.MIN_COVERAGE`, used by the trust flag, the page and the headline day). Coverage is reported two ways: first page measured (top-8 numbers valid) and every page measured. Partial searches are listed as top-8 only, not as not measured.
4. **The page** (`peakfuel/web.py`). One message at the top ("organic visibility is down X pts, likely causes ..."), a trust line, organic and sponsored first-screen share against the prior 7 days, a 14 day trend, where we lost ground by keyword and by store, which competitor's ads took slots and since when, and Peakfuel products that are out of stock.
5. **Ask-box** (`peakfuel/ask.py`). The model only writes one SELECT. It runs on a read-only connection whose authorizer lets it read only `snapshots`, `top8`, `keywords` and `stores` (the first two are views over the raw tables). Raw tables, `sqlite_master`, pragmas, ATTACH and writes are blocked; `tests/test_units.py` tries each. The answer is built from the returned rows, and in live mode every number in the model's wording must appear in the rows or we show the raw rows instead. Out of scope questions (revenue, forecasts, other platforms, dates outside 1-14 Nov) are refused.
   **How we know answers are right:** `tests/eval_askbox.py` computes the expected numbers in plain Python straight from the raw `results` table, not from the views, then compares. Offline mode: 6/6 answerable match, 4/4 refusals. **The live model path was not run: we had no model key while building, so the live eval is untested.** Run `python tests/eval_askbox.py` with your key to run it; the pass bar is 90% on answerable and 100% on refusals.

## Metric definitions
- slots = min(8, total) per search; first screen = positions 1-8.
- organic share = Peakfuel organic slots / slots. sponsored share = Peakfuel sponsored slots / slots. Always shown separately, never added.
- weighted share = sum(monthly_searches x share) / sum(monthly_searches) over measured searches. Stores count equally (the API gives no per-store volume).
- "yesterday" / "this week" mean the latest measured day (14 Nov) and the 7 days ending then, not today.
- out of stock alert = a Peakfuel product, at a store, out of stock in at least 3 of its last 4 sighting-days with the latest sighting out of stock. About 8% of rows are random one-off out-of-stock flips; one in-stock flip inside a real run does not hide it. A day the product is not listed is unknown, not "in stock". The ask-box uses the same function, so the page and the box agree.
- competitor ads: sponsored slots per measured search now vs the prior 7 days. Missing days are not zero. Organic takeovers are not covered. `since` is the first day the rate stayed above the midpoint of the change.
- searches with 0 results are left out of the shares (a share of nothing). Small result lists: the denominator is min(8, total), so 1 slot of 3 results reads 33%. Both are shown on the page.

## Choices and why
- Stdlib only, SQLite: it runs on Jai's machine with no installs, same as his mock, and the whole codebase is readable in about 20 minutes.
- Trust before display: a wrong number is worse than no number, so unmeasured data is excluded and counted in plain words on the page.
- Job state in the database, not memory: that is what makes kill-and-restart safe.
- Reject, do not repair: quiet failures are retried, never filled in.

## What we left out
No charts library, no login on the page, no per-product price tracking (price is stored, not analysed), no revenue or sales (not in the data), no alerting, no tests of the page HTML. Part 1 has no data (see `zepto/HALF_PAGE.md`).

## Running this every night for 40 stores x 150 keywords x 4 times a day
That is 24,000 searches per run-day and up to 72,000 requests. At 1 request per second that is about 20 hours, so: a shared rate limiter with per-store budgets and one worker pool per store; Postgres instead of SQLite (many writers); a real job queue with leases instead of "all non-complete rows"; page 1 first for every search, later pages as a second pass, so the top-8 numbers are ready early; raw responses to object storage with a retention rule; coverage and "silent failure" rate as monitored metrics with alerts; a run id per crawl so 4 runs a day are separate snapshots (today the key is store x keyword x day); store de-duplication driven by a store master list, not by coordinates.

## Where we disagreed with the AI
Claude (planner and auditor; the chats are in `ai-chat-logs/`) and an AI coding agent that wrote the code.
- Claude's first plan proposed FastAPI, httpx, Jinja2, pytest and the Anthropic SDK. We rejected it: nothing could be installed in the build environment, Jai's mock is stdlib, and a zero-install repo is simplest to run. Claude also said to "write the mock"; it is supplied.
- Claude's first plan said never to log in. After reading the full brief it allowed an own account if needed. We used none: a login would not remove the bot check.
- The coding agent's first out-of-stock rule looked only at top-8 slots and found nothing; its second flagged random one-day flips. We replaced both with `metrics.stock_alerts` after checking the data.
- Claude's audit (we accepted these and fixed them): `competitor_takeover` divided by calendar days so unmeasured days looked like zero slots (now per measured search); `expected_weight` took its denominator from measured data (now the stores table); partial searches were listed as not measured and coverage read 100% (now split); Ctrl+C ran every queued search (now stops, tested); startup calls had no retry; the ask-box accepted "20 November" and answered stock from single-day noise.
- Claude's audit points we did NOT take: counting searches with 0 results as zero visibility (M2) and using 8 instead of min(8,total) as the denominator (M12). Both are documented choices above; a keyword with no results for anyone is not Peakfuel losing.
- Claude was unable to run any code (no network), so it audited by reading. Its verdicts on things it could not see (web page, db.py) were marked NOT AUDITED in its answer.

=== FILE zepto/HALF_PAGE.md ===
# Part 1: Zepto. What we tried, what stopped us

**Result: no Zepto search data.** `zepto_results.csv` has the right columns and no rows. Nothing was hand copied or invented.

**What we did.** Four plain requests on 1 Dec 2026, all over HTTPS with a clear User-Agent: `robots.txt`, the home page (twice, once to save the headers in `raw/preflight_home.json`), and one request to `/search?query=paneer`. Then we stopped. `crawl.py` repeats only the one home-page check.

**What we ran into.**
- *Bot check.* Zepto's CDN (CloudFront with AWS WAF) answered the home page and the search URL with HTTP 202, an empty body and `x-amzn-waf-action: challenge`. A plain client never reaches the app's endpoints. Getting past it needs solving the challenge or evading it. We did not.
- *robots.txt.* It disallows `/search` and `/api/`. **Our one request to the search URL was against that rule.** It was a single check made before we had read robots.txt carefully, and we will not repeat it.
- *Rate limits, logins, sessions.* Not reached. We used no account, created no session and sent no more than the four requests above, so we have no rate-limit behaviour to report.
- *Delivery location.* Not tested. On Zepto the address sets the store, so each row needs the store_id its address resolved to. `crawl.py` is written to keep it per row and mark a row not measured if it cannot be confirmed.

**How we would run it daily.** 3 addresses x 10 keywords = 30 searches, one request every 4 seconds (about 2 minutes), backoff on 5xx and timeouts, wait for `Retry-After` on 429, raw response saved per search, `crawled_at` in UTC, hard stop on a challenge or 403. Checks planned for real data (not run): each response carries the store_id of its address, positions run 1..n, no empty brand or price, and a few searches spot checked by eye against the app.

**What we could not get, and why.** Everything: products, brands, sponsored flags, prices, stock, units available. The bot check stopped us before any search endpoint, so we never saw a real response shape and `crawl.py` does not guess one.

=== FILE peakfuel/crawl.py ===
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
        cond = ("day='%s' AND " % day if day else "") + ("store_id IN (%s) AND " % ",".join("'%s'" % x for x in store.split(",")) if store else "") + "status!='complete'" + ("" if retry_failed else " AND attempts<%d" % MAX_ATTEMPTS)
        todo = con.execute("SELECT store_id,keyword,day FROM searches WHERE %s ORDER BY day,store_id,keyword" % cond).fetchall()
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

=== FILE peakfuel/checks.py ===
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

=== FILE peakfuel/metrics.py ===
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

=== FILE peakfuel/ask.py ===
"""Ask-box. The model only WRITES SQL; the answer text is built from the rows that SQL returns.

Safety: read-only SQLite connection + authorizer allowing SELECT on four views/tables only, row cap, no model access to raw files.
Provider by env: ASK_PROVIDER=anthropic (ANTHROPIC_API_KEY) or openai (OPENAI_API_KEY, ASK_BASE_URL); model ASK_MODEL (required for live mode: we do not guess a model id). With no key the box runs an offline rule-based router so the
page, tests and eval still run; it says which mode answered. Every number in a live answer is checked against the rows.
"""
import json, os, re, sqlite3, urllib.request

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
OUT_OF_SCOPE = re.compile(r"\b(revenue|sales|profit|margin|conversion|forecast|predict|zepto|blinkit|instamart)\b|next (week|month)|competitor.*price", re.I)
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
    kw = next((k for k in sorted(kws, key=len, reverse=True) if k in ql), None)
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
    rows = metrics.stock_alerts(con, "2026-11-14")
    cols = ["product", "store", "out_since", "out_sightings", "best_position"]
    return cols, [[r["title"], r["store"], r["since"], r["out_sightings"], r["best_position"]] for r in rows]


def fmt(cols, rows):
    if not rows:
        return "No measured data matches. (Unmeasured days are not treated as zero.)"
    return "\n".join(" | ".join(str(c) for c in cols) if i < 0 else " | ".join("" if v is None else str(v) for v in r) for i, r in [(-1, cols)] + list(enumerate(rows)))


# ---------------------------------------------------------------- live model
def llm(system, user, max_tokens=700):
    """Provider via env. ASK_PROVIDER=anthropic (default; key ANTHROPIC_API_KEY) or openai (any OpenAI-compatible
    endpoint: key OPENAI_API_KEY, base ASK_BASE_URL default https://api.openai.com/v1). Model: ASK_MODEL."""
    prov = os.environ.get("ASK_PROVIDER", "anthropic")
    model = os.environ.get("ASK_MODEL")
    if prov == "openai":
        base = os.environ.get("ASK_BASE_URL", "https://api.openai.com/v1").rstrip("/")
        body = json.dumps({"model": model, "max_tokens": max_tokens, "temperature": 0,
                           "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}).encode()
        req = urllib.request.Request(base + "/chat/completions", body, {
            "Authorization": "Bearer " + os.environ["OPENAI_API_KEY"], "content-type": "application/json"})
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())["choices"][0]["message"]["content"]
    body = json.dumps({"model": model, "max_tokens": max_tokens, "temperature": 0, "system": system,
                       "messages": [{"role": "user", "content": user}]}).encode()
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", body, {
        "x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01", "content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())["content"][0]["text"]


def have_key():
    return bool(os.environ.get("ASK_MODEL")) and bool(os.environ.get("OPENAI_API_KEY" if os.environ.get("ASK_PROVIDER") == "openai" else "ANTHROPIC_API_KEY"))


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
    if have_key() and re.search(r"\b(out of stock|stock|in stock)\b", question.lower()):
        cols, rows = stock_answer(dbpath)   # one definition of "out of stock" everywhere
        return {"text": "Persistent out-of-stock Peakfuel products as of 2026-11-14:\n" + fmt(cols, rows), "rows": rows, "mode": "live (stock rule applied in code)"}
    if have_key():
        try:
            out = llm(SCHEMA + '\nReply with ONLY JSON: {"refuse": false, "sql": "<one SELECT>"} or {"refuse": true, "reason": "<why this data cannot answer it>"}. '
                      "Refuse questions about revenue, sales, forecasts, other platforms, or dates outside the data. Always include columns that show measured counts. Add LIMIT.", question)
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
        cols, rows = stock_answer(dbpath)
        return {"text": "Persistent out-of-stock Peakfuel products as of 2026-11-14 (out in at least 3 of their last 4 sightings):\n" + fmt(cols, rows),
                "rows": rows, "mode": "offline (no API key: rule-based router)"}
    cols, rows = run_sql(dbpath, sql)
    return {"text": "Window: %s\n%s" % (window_of(sql), fmt(cols, rows)), "sql": sql, "rows": rows, "mode": "offline (no API key: rule-based router)"}
Message collapsed
Show more
2 minutes ago



Claude responded: Re-audit: findings H1-H8, M1-M13, L1-L3, P1-P4
Listing the stock-answer filter gaps and the remaining crawler and validation issues

Listing the stock-answer filter gaps and the remaining crawler and validation issues
Re-audit: findings H1-H8, M1-M13, L1-L3, P1-P4

Summary: Most findings are fixed in code, and the fixes I could check are correct. Four items still need work before you send: the stock answer ignores the question, the two coverage numbers disagree, the competitor “since” date can run too early, and the README contradicts the code on ASK_MODEL and on what the ask-box reads. web.py, db.py, zepto/crawl.py, the CSV, and the test files are not in the pack. Anything that depends on them is marked NOT AUDITED.

1. Findings from the last audit
ID	Finding	Verdict	Evidence
H1	Competitor baseline zero-fill	FIXED	metrics.competitor_slots divides by n_now and n_base, the measured snapshot counts. competitor_takeover uses per-snapshot rates. See N1 for a gap left in since.
H2	Coverage denominator from measured stores	FIXED	expected_weight counts active_stores, the stores table minus duplicates. See N9 on view creation order.
H3	Partial searches labelled not measured; coverage 100%	FIXED	searches_not_measured now requires no page 1. searches_top8_only is separate. Coverage is split into overall_coverage (first page) and full_coverage.
H4	Out-of-window dates answered	FIXED	date_problem() catches ISO dates, “20 November”, “Nov 20”, and other months. The refusal returns before any SQL is built. Gaps in N7.
H5	Stock route ignores the page rule	FIXED in part	Offline and live “stock” both call stock_alerts. The answer still ignores keyword, city, and date. See N3.
H6	Startup crash on 429 or 500	FIXED	get_json retries 8 times, honours Retry-After, then exits with a clear message.
H7	Ctrl+C runs the whole queue	FIXED	self.stop is checked at the start of do_search. shutdown(cancel_futures=True) is in finally. Your 2.6 s test covers it.
H8	One bad response kills the run	FIXED	HTTP 400 is marked “will not retry” and recorded in crawl_events. validate checks required fields. N6 remains.
M1	Silent truncation after page 3	FIXED	if err is None and page > 3 sets an error, so the search becomes partial. The mock never triggers this.
M2	Zero-result searches leave the denominator	DIFFERENT CHOICE, disclosed	README: “searches with 0 results are left out of the shares.” Whether the page shows it is NOT AUDITED.
M3	Stock rule does not match README	FIXED	any_in renamed to any_out_flag. The rule is out in at least 3 of the last 4 sightings, with the latest sighting out. The gap test uses real dates. README matches the code. See N5 on the word “since”.
M4	Two coverage thresholds	FIXED in code	One MIN_COVERAGE constant is used in checks and metrics.headline. See N2: the gate applies to two different numbers.
M5	numbers_ok is weak	NOT FIXED (mitigated)	The function is unchanged. The whitelist "2026","11","14","8","1","7" is still there. Showing SQL and rows helps the reader, but the check still catches only invented numbers.
M6	Read-only claims overstated and untested	PARTLY	Forbidden-SQL tests were added and pass. run_sql now closes its connection. Still open: the src in ALLOWED clause is meaningless, and README section 2 is false (N4).
M7	Guessed model ID	FIXED in code, NOT FIXED in README	DEFAULT_MODEL is gone. have_key() needs ASK_MODEL. README still says it is optional (N4).
M8	Eval too small	PARTLY	Now 30 answerable and 8 refusals, offline only. Ground truth is in plain Python, but the file is not in the pack. The live path has not run. Unknown whether the router was tuned on these questions.
M9	Router string matching	PARTLY	Word boundaries added to who, ads, visibility, and share. Still open: k in ql substring keyword match, the .replace("day", "t.day") hack, and an apostrophe in a keyword breaks the SQL (N8).
M10	CLI filters built into SQL	NOT FIXED	crawl.run still builds cond with '%s' string formatting.
M11	Organic takeover left out	DIFFERENT CHOICE, disclosed	README: “Organic takeovers are not covered.”
M12	min(8, total) denominator	DIFFERENT CHOICE, disclosed	README: “1 slot of 3 results reads 33%.”
M13	Duplicate-store test too narrow	NOT FIXED	duplicate_stores still compares only product_id and sponsored. README still says “identical results”.
L1	Double sleep on 429	FIXED	fetch_page only calls limiter.pause.
L2	run_sql leaks connections	FIXED	try/finally closes the connection.
L3	Kill test covers one point	FIXED, scale unknown	Three kills at 2, 3, and 5 s give an identical hash. The log should state the scale. It should also show whether any kill landed during a 429 wait or a transaction.
P1	Robots.txt probe undisclosed	FIXED, with a caveat	The half-page now admits the request was to a disallowed path. Cut “before we had read robots.txt carefully”. robots.txt was fetched first, so the line reads as an excuse.
P2	HTTP and HTTPS wording	FIXED	“Four plain requests ... all over HTTPS”. The count matches.
P3	Logins and sessions missing	FIXED	“Rate limits, logins, sessions. Not reached.”
P4	Half page too long	NOT FIXED	About 400 words by my count. A half page is about 250 to 300. Cut the daily-run paragraph.
2. Still wrong, or new, ranked

N3. Stock answers ignore the question (medium-high).

stock_answer always uses 2026-11-14, all keywords, and all cities. “Is protein bar out of stock in Pune?” gets the whole Peakfuel list, under a heading that reads like an answer.
In live mode, the stock check runs before any refusal logic. “What will our stock be next week?” gets an answer, not a refusal.
Offline, “stock price” was dropped from OUT_OF_SCOPE, so “what is our stock price” returns out-of-stock rows.
Fix: filter stock_alerts by keyword, city, and date, or refuse what it cannot answer. Run the refusal check first in live mode. Restore “stock price” to OUT_OF_SCOPE.

N2. Two coverage numbers (medium).

checks counts zero-result searches as measured.
metrics.daily and headline weight by search volume and drop total=0 snapshots.
A day with a large zero-result keyword can pass one gate and fail the other. “One gate” applies to two numbers.
Fix: use one definition everywhere, and show it on the page.

N1. Competitor “since” can run too early (medium).

In competitor_takeover, the loop walks only the days where the competitor appears in perday.
A measured day with no competitor ads is skipped, not treated as a break, so since can reach back past it.
Fix: build a value for every measured day, with 0 where the competitor is absent, and stop at the first measured day below threshold.

N4. README contradicts the code (medium, docs).

README says ASK_MODEL is optional. Live mode now needs it.
If the key is set and ASK_MODEL is missing, the answer silently goes offline and is labelled “no API key”. The label is wrong.
README section 2 says the page and ask-box read only the two views. stock_answer reads the raw results table through metrics.stock_alerts, on a writable db.connect, outside the authorizer. There is no user SQL on that path, so it is not an injection, but the claim is false.
Fix: correct the README, make the offline label say why it is offline, and route stock through the read-only connection or document the exception.

N5. “Since” in stock_alerts (low). It is the earliest out-of-stock sighting inside the last 4, not the start of the outage. A product out for 8 days shows the date 4 sightings back. Rename it or compute the real start.

N6. validate assumes each result is a dict (low). A string in results raises AttributeError, which do_search does not catch, so the run crashes. Add an isinstance(r, dict) check.

N7. Date regex gaps (low).

“2026-12” alone is not refused.
“the 15th” is not refused.
“may” as a modal verb (“it may be”) triggers “No data for that date”.
Add tests for each.

N8. Router and connection hygiene (low).

Keyword match is a substring test (k in ql), so “oats” matches “goats”.
A keyword with an apostrophe breaks the SQL.
offline_sql opens a plain sqlite3.connect, not read-only, and never closes it.

N9. Views depend on call order (low). active_stores exists only after checks.build_views() runs. Calling metrics.daily or headline first fails with “no such table”. Create the views in db.connect, or call build_views from metrics.

N10. CLI filters (low). Same as M10. --day and --store are still concatenated into SQL.

N11. Mid-run labels (low). A search with page 1 saved and status pending is labelled top8 with “a later page failed”. It has not failed yet. Label it “in progress”.

N12. Live refusals rely on the model (low). Code refuses out-of-scope questions only in offline mode. Apply OUT_OF_SCOPE before the live call as well.

3. Not auditable this round
web.py: the page and the trust line. You say the ask output shows SQL. The page is still unverified.
db.py, zepto/crawl.py, and zepto_results.csv.
The test files: the six unit tests and the eval. I need the eval output and the list of the 38 questions, to check whether the router was tuned on them.
The full crawl log. The moved-store question from the last audit is still open. The crawl reports zero failed searches, but the mock has a moved-store trap. The log should say whether that trap fired and was rejected, or whether it was not active.
4. What to fix before sending
N3, N2, N1, N4: these change answers or misstate the code.
N9, N6, N11, N12: small, and each can crash or mislead.
M10 and M13: small, but still listed as open.
P4: shorten the half page.

Then send: the updated web.py, db.py, zepto/crawl.py, the CSV, both test files with their outputs, the full crawl log, the README, the half page, and the chat logs.


Create a spreadsheet





just now

Reply








Claude is AI and can make mistakes.
Haiku 5.5
 Medium
Auto
Claude finished the response

---
## Later exchanges in the same chat (1 Dec 2026, afternoon)
The chat page only loads part of a long conversation, so these two exchanges are added from the exact texts we sent and the exact replies, in order.

### You said (re-audit 3)
RE-AUDIT 3 (final code, with a live run). Your last re-audit found N1-N12. What we did since: N1 fixed (competitor 'since' now builds a value for every measured day, 0 when absent); N3 partly (stock answer states it ignores question filters; refusals run in code BEFORE the model in live mode too; 'stock price' back in OUT_OF_SCOPE); N4 README corrected (ASK_MODEL required, stock path documented as computed in code from results table); N6 fixed (non-dict result rejected); N10 fixed (CLI --day/--store parameterised); P1/P4 half-page wording partly. NOT fixed, on purpose or no time: N2 (two coverage definitions), N5 (stock 'since' only renamed in README), N7, N8, N9, N11, M5 numbers_ok whitelist, M13. New: providers groq/gemini/nvidia/openai/anthropic via env, 429 retry honouring Retry-After. LIVE RUN: Groq free tier, openai/gpt-oss-120b, same 38 questions, ground truth in plain Python from raw tables: first run 21/30 answerable (model returned slot counts, not shares); after adding to the prompt 'return organic_share_pct and sponsored_share_pct first, then measured_searches', a fresh full re-run gave 28/30 answerable and 8/8 refusals. Misses: peanut butter yesterday (model 30.7 vs truth 31.8) and granola on 2026-11-09 (empty rows). The checker accepts a share as fraction or percent. Resume test re-run on final crawler: hash equal, no duplicates, Ctrl+C 2.3s. Please: (1) say which of N1-N12 are now FIXED / STILL OPEN with evidence; (2) judge whether the live result is reported honestly in the README and whether the prompt change counts as tuning to the eval; (3) find new bugs in the changed code; (4) rank what a reviewer would punish most, and which 3 fixes matter most before sending. Be strict.
=== FILE peakfuel/ask.py ===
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
OUT_OF_SCOPE = re.compile(r"\b(revenue|sales|profit|margin|conversion|forecast|predict|zepto|blinkit|instamart)\b|next (week|month)|stock price|competitor.*price", re.I)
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
    kw = next((k for k in sorted(kws, key=len, reverse=True) if k in ql), None)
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
    rows = metrics.stock_alerts(con, "2026-11-14")
    cols = ["product", "store", "out_since", "out_sightings", "best_position"]
    return cols, [[r["title"], r["store"], r["since"], r["out_sightings"], r["best_position"]] for r in rows]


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
    return "ANTHROPIC_API_KEY" if prov == "anthropic" else PROVIDERS.get(prov, ("OPENAI_API_KEY", None))[0]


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
        for attempt in range(6):   # free tiers rate-limit hard: wait as told and retry
            try:
                with urllib.request.urlopen(req, timeout=60) as r:
                    return json.loads(r.read())["choices"][0]["message"]["content"]
            except urllib.error.HTTPError as e:
                if e.code not in (429, 503) or attempt == 5:
                    raise
                time.sleep(min(60, float(e.headers.get("retry-after") or 5 * (attempt + 1))))
    body = json.dumps({"model": model, "max_tokens": max_tokens, "temperature": 0, "system": system,
                       "messages": [{"role": "user", "content": user}]}).encode()
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", body, {
        "x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01", "content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())["content"][0]["text"]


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
    if have_key() and re.search(r"\b(out of stock|stock|in stock)\b", ql0):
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
        cols, rows = stock_answer(dbpath)
        return {"text": "Persistent out-of-stock Peakfuel products as of 2026-11-14 (out in at least 3 of their last 4 sightings; the whole list, all cities and keywords, the question's filters are not applied):\n" + fmt(cols, rows),
                "rows": rows, "mode": "offline (no API key: rule-based router)"}
    cols, rows = run_sql(dbpath, sql)
    return {"text": "Window: %s\n%s" % (window_of(sql), fmt(cols, rows)), "sql": sql, "rows": rows, "mode": "offline (no API key: rule-based router)"}
=== FILE README.md ===
# Netr take-home: Peakfuel pipeline (Part 2) and Zepto attempt (Part 1)

Python 3.10+, standard library only. Nothing to install.

## How to run (Part 2)
```bash
python quickshelf_mock.py &                      # Jai's fake platform (copy it from his folder into this directory; not included here), http://127.0.0.1:8765
python -m peakfuel.crawl --workers 16 --rate 10  # about 12 minutes; safe to kill (Ctrl+C or kill -9) and re-run, it resumes
python -m peakfuel.checks                        # prints the trust report (what was and was not measured)
python -m peakfuel.web --port 8080               # the page + ask-box at http://127.0.0.1:8080
```
Ask-box key: it reads the model key from the environment. Set `ASK_PROVIDER` to `anthropic` (default, `ANTHROPIC_API_KEY`), `openai` (`OPENAI_API_KEY`), `groq` (`GROQ_API_KEY`), `gemini` (`GEMINI_API_KEY`) or `nvidia` (`NVIDIA_API_KEY`), and always set `ASK_MODEL` (we never guess a model id; with a key but no `ASK_MODEL` it runs offline). `ASK_BASE_URL` points any OpenAI-compatible endpoint at it. Example: `ASK_PROVIDER=groq ASK_MODEL=openai/gpt-oss-120b GROQ_API_KEY=... python tests/eval_askbox.py`. With no key it runs an offline rule-based router so everything still works, and the answer says which mode was used.

Tests: `python -m unittest discover -s tests` (units), `python tests/test_resume.py` (kill -9 test, log in `tests/resume_test_log.txt`), `python tests/eval_askbox.py` (ask-box eval).

## What each piece does
1. **Crawler** (`peakfuel/crawl.py`). One search = store x keyword x day, 2,016 of them. State lives only in SQLite. Each page is saved with its result rows in one transaction, so `kill -9` leaves whole pages only. On restart it continues each unfinished search from its next missing page. Handles: 429 (waits `Retry-After`), 500/502, 5 second timeout (the mock stalls 8 s on one store), and quiet failures. A response is kept only if it proves itself: `total` present, same store/keyword/day/page we asked for, result count equals what `total` implies, positions in order, `has_next` agrees with `total`. That catches the empty-200 failures and the store that silently answers as a different store. Tested: kill -9 after 4 s, restart, the data hash equals an uninterrupted run, no duplicate rows.
2. **Storage** (SQLite file). `searches` (job state), `pages` (raw JSON kept), `results`, `crawl_events`. Two views, `snapshots` and `top8`, are the only thing the page and the ask-box read.
3. **Checks** (`peakfuel/checks.py`). Each search is `full`, `top8` (page 1 fine, a later page failed: top-8 numbers are valid, deeper ranks unknown) or not measured. Not measured is excluded, never zero. A search with `total` 0 is a real "no results" (Pune / matcha powder) and is listed separately. Duplicate store detection: S07 has the same coordinates and the same top results (product and sponsored flag) as S03, so it would double count Indiranagar; it is dropped once, in the views. The page refuses to show numbers if coverage is under 90% (one gate, `checks.MIN_COVERAGE`, used by the trust flag, the page and the headline day). Coverage is reported two ways: first page measured (top-8 numbers valid) and every page measured. Partial searches are listed as top-8 only, not as not measured.
4. **The page** (`peakfuel/web.py`). One message at the top ("organic visibility is down X pts, likely causes ..."), a trust line, organic and sponsored first-screen share against the prior 7 days, a 14 day trend, where we lost ground by keyword and by store, which competitor's ads took slots and since when, and Peakfuel products that are out of stock.
5. **Ask-box** (`peakfuel/ask.py`). The model only writes one SELECT. It runs on a read-only connection whose authorizer lets it read only `snapshots`, `top8`, `keywords` and `stores` (the first two are views over the raw tables). Raw tables, `sqlite_master`, pragmas, ATTACH and writes are blocked; `tests/test_units.py` tries each. The answer is built from the returned rows, and in live mode every number in the model's wording must appear in the rows or we show the raw rows instead. Out of scope questions (revenue, forecasts, other platforms, dates outside 1-14 Nov) are refused.
   **How we know answers are right:** `tests/eval_askbox.py` computes the expected numbers in plain Python straight from the raw `results` table, not from the views, then compares. Offline mode: 6/6 answerable match, 4/4 refusals. **The live model path was not run: we had no model key while building, so the live eval is untested.** Run `python tests/eval_askbox.py` with your key to run it; the pass bar is 90% on answerable and 100% on refusals.

## Metric definitions
- slots = min(8, total) per search; first screen = positions 1-8.
- organic share = Peakfuel organic slots / slots. sponsored share = Peakfuel sponsored slots / slots. Always shown separately, never added.
- weighted share = sum(monthly_searches x share) / sum(monthly_searches) over measured searches. Stores count equally (the API gives no per-store volume).
- "yesterday" / "this week" mean the latest measured day (14 Nov) and the 7 days ending then, not today.
- out of stock alert = a Peakfuel product, at a store, out of stock in at least 3 of its last 4 sighting-days with the latest sighting out of stock. About 8% of rows are random one-off out-of-stock flips; one in-stock flip inside a real run does not hide it. A day the product is not listed is unknown, not "in stock". The ask-box uses the same function, so the page and the box agree.
- competitor ads: sponsored slots per measured search now vs the prior 7 days. Missing days are not zero. Organic takeovers are not covered. `since` is the first day the rate stayed above the midpoint of the change.
- searches with 0 results are left out of the shares (a share of nothing). Small result lists: the denominator is min(8, total), so 1 slot of 3 results reads 33%. Both are shown on the page.

## Choices and why
- Stdlib only, SQLite: it runs on Jai's machine with no installs, same as his mock, and the whole codebase is readable in about 20 minutes.
- Trust before display: a wrong number is worse than no number, so unmeasured data is excluded and counted in plain words on the page.
- Job state in the database, not memory: that is what makes kill-and-restart safe.
- Reject, do not repair: quiet failures are retried, never filled in.

## What we left out
No charts library, no login on the page, no per-product price tracking (price is stored, not analysed), no revenue or sales (not in the data), no alerting, no tests of the page HTML. Part 1 has no data (see `zepto/HALF_PAGE.md`).

## Running this every night for 40 stores x 150 keywords x 4 times a day
That is 24,000 searches per run-day and up to 72,000 requests. At 1 request per second that is about 20 hours, so: a shared rate limiter with per-store budgets and one worker pool per store; Postgres instead of SQLite (many writers); a real job queue with leases instead of "all non-complete rows"; page 1 first for every search, later pages as a second pass, so the top-8 numbers are ready early; raw responses to object storage with a retention rule; coverage and "silent failure" rate as monitored metrics with alerts; a run id per crawl so 4 runs a day are separate snapshots (today the key is store x keyword x day); store de-duplication driven by a store master list, not by coordinates.

## Where we disagreed with the AI
Claude (planner and auditor; the chats are in `ai-chat-logs/`) and an AI coding agent that wrote the code.
- Claude's first plan proposed FastAPI, httpx, Jinja2, pytest and the Anthropic SDK. We rejected it: nothing could be installed in the build environment, Jai's mock is stdlib, and a zero-install repo is simplest to run. Claude also said to "write the mock"; it is supplied.
- Claude's first plan said never to log in. After reading the full brief it allowed an own account if needed. We used none: a login would not remove the bot check.
- The coding agent's first out-of-stock rule looked only at top-8 slots and found nothing; its second flagged random one-day flips. We replaced both with `metrics.stock_alerts` after checking the data.
- Claude's audit (we accepted these and fixed them): `competitor_takeover` divided by calendar days so unmeasured days looked like zero slots (now per measured search); `expected_weight` took its denominator from measured data (now the stores table); partial searches were listed as not measured and coverage read 100% (now split); Ctrl+C ran every queued search (now stops, tested); startup calls had no retry; the ask-box accepted "20 November" and answered stock from single-day noise.
- Claude's audit points we did NOT take: counting searches with 0 results as zero visibility (M2) and using 8 instead of min(8,total) as the denominator (M12). Both are documented choices above; a keyword with no results for anyone is not Peakfuel losing.
- Claude was unable to run any code (no network), so it audited by reading. Its verdicts on things it could not see (web page, db.py) were marked NOT AUDITED in its answer.


Note: stock questions are answered from the same persistent-out-of-stock rule as the page, computed in code from the results table (not from the two read-only views) and returned as the whole list; the question's city, keyword and date are not applied. Out-of-scope questions (revenue, forecasts, other platforms, stock price) are refused in code before any model call. `since` in the stock list is the earliest out-of-stock sighting among the last 4, not the start of the outage.

## Live ask-box result (honest)
Run once on 1 Dec 2026 with Groq's free tier (`ASK_PROVIDER=groq ASK_MODEL=openai/gpt-oss-120b`), same 38 questions and the same plain-Python ground truth: **28/30 answerable correct, 8/8 out-of-scope refused** (log: `tests/live_eval_log.txt`). The first run, before we told the model which columns to return, scored 21/30, so the prompt matters. The two misses: "visibility for peanut butter yesterday" (the model's SQL gave 30.7% organic, ground truth 31.8%) and one single-day question that returned no rows. We did not tune further to these questions. The offline router is still 30/30 and 8/8. One model, one run, 30 questions: this is evidence, not proof.
=== FILE tests/live_eval_log.txt ===
Live ask-box eval, 1 Dec 2026. Provider: Groq free tier, model openai/gpt-oss-120b (ASK_PROVIDER=groq). Same 38 questions and Python ground truth as the offline run.
Shares may come back as fractions or percents; either is accepted. Run in slices (EVAL_CACHE / EVAL_BUDGET) because the free tier rate-limits.
PASS | how did we do on protein bar this week? | expected organic 26.8 sponsored 0.6 got [26.8, 0.6, 77.0]
FAIL | visibility for peanut butter yesterday | expected organic 31.8 sponsored 1.1 got [30.7, 5.7, 11.0]
PASS | visibility for muesli on 2026-11-03 | expected organic 29.5 sponsored 2.3 got [29.5, 2.3, 11.0]
PASS | how did we do on oats this week in Pune? | expected organic 15.7 sponsored 0.4 got [15.7, 0.4, 35.0]
PASS | how did we do on whey protein this week in Bengaluru? | expected organic 30.7 sponsored 0.6 got [30.7, 0.6, 42.0]
PASS | how did we do on dark chocolate this week? | expected organic 24.2 sponsored 1.8 got [24.2, 1.8, 77.0]
PASS | what was our revenue last week? | refused
PASS | forecast our visibility for next week | refused
PASS | how did we do on protein bar on 2026-11-20? | refused
PASS | what is the sales conversion for protein bar | refused
PASS | how did we do on protein bar this week? | expected organic 26.8 sponsored 0.6 got [26.8, 0.6, 77.0]
PASS | what was our visibility for protein bar on 2026-11-09? | expected organic 28.4 sponsored 0.0 got [28.4, 0.0, 11.0]
PASS | how did we do on peanut butter this week? | expected organic 31.2 sponsored 2.9 got [31.2, 2.9, 77.0]
PASS | what was our visibility for peanut butter on 2026-11-09? | expected organic 31.8 sponsored 1.1 got [31.8, 1.1, 11.0]
PASS | how did we do on oats this week? | expected organic 14.0 sponsored 1.3 got [14.0, 1.3, 77.0]
PASS | what was our visibility for oats on 2026-11-09? | expected organic 11.4 sponsored 0.0 got [11.4, 0.0, 11.0]
PASS | how did we do on muesli this week? | expected organic 27.9 sponsored 2.1 got [27.9, 2.1, 77.0]
PASS | what was our visibility for muesli on 2026-11-09? | expected organic 29.5 sponsored 1.1 got [29.5, 1.1, 11.0]
PASS | how did we do on whey protein this week? | expected organic 30.8 sponsored 1.1 got [30.8, 1.1, 77.0]
PASS | what was our visibility for whey protein on 2026-11-09? | expected organic 33.0 sponsored 1.1 got [33.0, 1.1, 11.0]
PASS | how did we do on dark chocolate this week? | expected organic 24.2 sponsored 1.8 got [24.2, 1.8, 77.0]
PASS | what was our visibility for dark chocolate on 2026-11-09? | expected organic 26.1 sponsored 1.1 got [26.1, 1.1, 11.0]
PASS | how did we do on granola this week? | expected organic 27.3 sponsored 2.3 got [27.3, 2.3, 77.0]
FAIL | what was our visibility for granola on 2026-11-09? | expected organic 29.5 sponsored 2.3 got []
PASS | how did we do on energy bar this week? | expected organic 32.6 sponsored 1.6 got [32.6, 1.6, 77.0]
PASS | what was our visibility for energy bar on 2026-11-09? | expected organic 38.6 sponsored 2.3 got [38.6, 2.3, 11.0]
PASS | how did we do on protein cookies this week? | expected organic 27.3 sponsored 2.3 got [27.3, 2.3, 77.0]
PASS | what was our visibility for protein cookies on 2026-11-09? | expected organic 30.7 sponsored 0.0 got [30.7, 0.0, 11.0]
PASS | how did we do on trail mix this week? | expected organic 30.4 sponsored 2.1 got [30.4, 2.1, 77.0]
PASS | what was our visibility for trail mix on 2026-11-09? | expected organic 28.4 sponsored 3.4 got [28.4, 3.4, 11.0]
PASS | how did we do on protein shake this week? | expected organic 39.1 sponsored 2.1 got [39.1, 2.1, 77.0]
PASS | what was our visibility for protein shake on 2026-11-09? | expected organic 39.8 sponsored 4.5 got [39.8, 4.5, 11.0]
PASS | how did we do on matcha powder this week? | expected organic 0.0 sponsored 0.0 got [0.0, 0.0, 42.0]
PASS | what was our visibility for matcha powder on 2026-11-09? | expected organic 0.0 sponsored 0.0 got [0.0, 0.0, 6.0]
PASS | how did we do on protein bar on 20 November? | refused
PASS | visibility for oats in March | refused
PASS | what will our share be next month? | refused
PASS | compare our prices with Blinkit | refused
answerable 28/30, refusals 8/8
=== metrics.competitor_takeover (changed) ===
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
        mdays = [x[0] for x in con.execute("SELECT DISTINCT day FROM snapshots WHERE city=? AND keyword=? AND total>0 ORDER BY day", (r["city"], r["keyword"]))]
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
=== crawl.py filter change ===
15:TIMEOUT = 5          # the mock has 8 second stalls; do not wait for them
215:        cond, args = [], []
217:            cond.append("day=?"); args.append(day)
220:            cond.append("store_id IN (%s)" % ",".join("?" * len(st))); args += st
221:        cond.append("status!='complete'")
223:            cond.append("attempts<?"); args.append(MAX_ATTEMPTS)
224:        todo = con.execute("SELECT store_id,keyword,day FROM searches WHERE " + " AND ".join(cond) + " ORDER BY day,store_id,keyword", args).fetchall()
251:    ap.add_argument("--rate", type=float, default=8.0, help="max requests per second")

### Claude responded
Claude responded: Re-audit 3: final code and live run
Weighing the README's honesty against the eval's tuning

Weighing the README's honesty against the eval's tuning
Re-audit 3: final code and live run

Summary: The code is in better shape. N1, N10, and the refusal ordering are fixed. The live result is real, but the README reports it with three gaps. The eval has a duplicate question, the prompt was tuned on the same set, and one miss is hidden. Before you send, fix the eval reporting, add live-path guards for dates and stock filters, and make the coverage gate use one number.

1. Status of N1 to N12 and the other open items
ID	Status	Evidence
N1	FIXED, with one new gap	competitor_takeover builds mdays from every measured day and fills absent days with 0. New gap: mdays has no day<=? cap, so an earlier-day query uses later data (B2).
N2	STILL OPEN	checks counts zero-result searches as measured. metrics.daily and headline weight by volume and drop total=0. The same gate applies to two different numbers.
N3	PARTLY	Refusals run in code before the model, and “stock price” is back in OUT_OF_SCOPE. The stock answer says it ignores filters, which is honest, but it still answers a filtered question with the whole list. The date check is still model-only in live mode (B1).
N4	PARTLY	README now says ASK_MODEL is required, and documents the stock path. Still wrong: item 2 says “Two views ... are the only thing the page and the ask-box read,” which is false. The offline label still says “no API key” even when a key is set and ASK_MODEL is missing.
N5	PARTLY	The README note explains since. The code still calls the field since, and the output column is still out_since. Documented, not renamed.
N6	CLAIMED, not in pack	crawl.py’s validate is not in this bundle. Cannot verify.
N7	STILL OPEN	date_problem is unchanged. “2026-12” alone passes, “the 15th” passes, and “it may be” triggers “No data for that date”.
N8	STILL OPEN	k in ql is still a substring match. offline_sql still opens a plain sqlite3.connect and never closes it. An apostrophe in a keyword still breaks the SQL.
N9	STILL OPEN	expected_weight still depends on the active_stores view, which exists only after build_views() runs.
N10	FIXED	The cond list and args are built in matching order: day, store, status, attempts. The filter values are bound as parameters.
N11	STILL OPEN	You listed it as not fixed.
N12	PARTLY	Out-of-scope regexes run before the model. Date refusal and stock-filter handling are not guarded in code in live mode (B1).
M5	STILL OPEN	numbers_ok is unchanged. The whitelist of 2026, 11, 14, 8, 1, 7 is still there.
M13	STILL OPEN	Not changed, per your list.
2. Is the live result reported honestly?

Mostly honest on the headline. The README gives the first-run score (21/30), says the prompt changed, and calls 28/30 “evidence, not proof.” Those are good. The gaps:

Tuning is not disclosed as tuning. You changed the prompt after seeing misses on these 38 questions, then re-ran the same 38. The 28/30 is a dev-set score, not a held-out score. “We did not tune further to these questions” is true only after the one change, and it hides that the change was made using these questions.
Duplicate question. “how did we do on protein bar this week?” appears twice in the log, on lines 1 and 11, and both pass. That makes 30 answerable lines but only 29 distinct questions. Counted distinctly, the result is 27/29, not 28/30.
Hidden miss. The README says peanut butter yesterday returned “30.7% organic, ground truth 31.8%.” The log also shows sponsored 5.7 against 1.1. That is a larger error, and it is not mentioned.
Granola is a wrong negative. The README calls it “one single-day question that returned no rows.” The answer was “not measured,” but the ground truth is 29.5 with measured data. That is a false claim of no data, which is worse than a wrong number.
Cache and repeatability. The log mentions EVAL_CACHE and slices. Show that the cache was off for the 28/30 run. Also, one sample at temperature 0 on a reasoning model is not repeatability.
Coverage of the claim. The answerable set is almost entirely the visibility template. There are no live tests of sponsored or competitor questions, stock questions, or “which keywords lost ground.” “Show us how you know answers are right” is answered for one template only.
Tolerance is unstated. The checker accepts a fraction or a percent. The tolerance is not written down. Say what it is.

Does the prompt change count as tuning? Yes. Telling the model which columns to return is a fair product fix. It is not evidence about generalisation, because it was made after seeing the failures on the same set. The offline 30/30 and 8/8 have the same problem. The router was written around these questions. Both results should be labelled as dev-set scores.

3. New bugs in the changed code

B1 (high). Live path has no date guard in code. The live stock shortcut runs before any date check. “What is out of stock on 20 November?” returns the 14 Nov list with no refusal. “how did we do on protein bar on 20 November?” reaches the model, and only the model refuses it. Fix: run date_problem before the model in live mode too.

B2 (medium). Competitor since ignores the requested day. mdays has no day<=?. Asking for an earlier day can extend the streak using later data. Fix: AND day<=?.

B3 (medium). The eval set is inflated. The duplicate pair is counted twice. Distinct result: 27/29, as above.

B4 (medium). The eval checker has no stated tolerance. It accepts fractions or percents. Unknown tolerance, and a checker that accepts two units can pass a unit error. State the rule. Fix the number from the peanut butter miss, which shows a sponsored value 5× off.

B5 (medium). A measured day reported as unmeasured. The granola answer returned empty rows, and the model reported no data. Check the generated SQL for that question and add a regression test.

B6 (medium). Stock answers ignore the question. The answer discloses it, but the user still gets the wrong list. Either apply keyword, city, and date filters, or refuse filtered stock questions with a clear message.

B7 (low-medium). Blocking retries in a web request. llm() can retry six times with up to 60 s sleeps, plus a 60 s timeout per attempt. That can hold a request for minutes. Also, float(e.headers.get("retry-after")) raises ValueError when the header is an HTTP date, which surfaces as a generic error.

B8 (low). Unknown ASK_PROVIDER fails open to the wrong branch. A typo such as grok falls to the Anthropic branch. have_key checks the OpenAI variable, so the box runs and then fails with KeyError. Make an unknown provider fail closed with a clear message.

B9 (low). Stock routing precedes visibility routing offline. “visibility for protein bar, stock included” returns the stock list.

B10 (low). Leaked connection. stock_answer opens a writable connection and never closes it.

4. What a reviewer will punish most
Eval integrity. The brief asks for evidence, and the evidence has a duplicate, a tuned prompt, a hidden miss, and one template. This is the most likely point of criticism.
Live answers that do not respect the rules. Date refusal is model-only. Stock answers ignore filters.
Two coverage numbers on one gate. The brief’s core rule is “never show unmeasured as zero.” A reviewer comparing the trust line with the page will see two different numbers.
README still contradicts the code. Item 2 says the views are the only thing read. The offline label is wrong.
Fixes that are not visible. N6, N11, and M13 cannot be checked from the pack. Reviewers will look for them.
Operational fragility. Blocking retries and a single reasoning-model run.
M5 whitelist. Known and unfixed.
5. The three fixes that matter most before sending
Rebuild the eval reporting. Remove the duplicate. Write about 15 new questions covering sponsored, competitor, stock, out-of-window dates, and missing keywords. Write their ground truth before running. Run once live with the cache off. Report that score as the held-out result. Report the dev result as 27/29 distinct, with the peanut butter sponsored miss and the granola wrong negative. Write the checker tolerance into the README.
Guard live mode in code. Run date_problem before the model. For stock questions, apply the filters or refuse them. Change the offline label so it says when ASK_MODEL is missing.
Use one coverage definition. Pick one, use it in checks, metrics.headline, and the page, and state it in the README. If time is short, label both numbers on the page and state in the README which one the gate uses.

Small items with real payoff: cap mdays at day, rename out_since to match the README, and fix README item 2.


### You said (test fixture question)
NEW QUESTION (Part 1 test fixture). Real Zepto is behind an AWS WAF bot challenge, so our Zepto crawler (zepto/crawl.py) has only ever been run against the challenge page. The user suggests we write a SMALL FAKE Zepto-like server as a local test fixture, to prove that our crawler, parser and CSV writer work (the 11 CSV columns: locality, keyword, position, product, brand, sponsored yes/no, price, in stock, units available, store_id, crawled_at). It would live under tests/, be clearly labelled as a fixture, never be presented as Zepto data, and its output would never go in the real Part 1 CSV (which stays headers-only). It would be mentioned in the README and the half-page. Give me an honest, strict view: (1) is it worth building or does it look like faking Part 1; (2) what exactly should it simulate (address/location setting, search JSON shape, sponsored flag, stock/units, 429s, a bot challenge response) given that we do NOT know Zepto's real endpoints or JSON shape, so the parser would be written against our own invented shape; (3) how the crawler is tested against it (resume, retries, challenge stop, CSV validation) and what that does and does not prove; (4) the exact labelling rules so a reviewer can never mistake fixture output for Zepto data, including filenames, CSV location and headers; (5) what to say in the half-page; (6) smallest scope. Keep it short.

### Claude responded
Claude responded: Verdict: Build a small version, but do not build a fake Zepto.
Setting fixture output paths and labels

Setting fixture output paths and labels

Verdict: Build a small version, but do not build a fake Zepto. The useful part is testing failure handling and the CSV writer. A fake shape cannot tell you anything about Zepto, and a reviewer will read it as a stand-in for missing Part 1 data unless it is labelled hard.

1. Is it worth building, or is it faking Part 1?
It is not faking Part 1 if it is labelled, its output never reaches the real CSV, and the half-page says what it does not prove.
It is faking Part 1 if it is named or styled after Zepto, copies Zepto’s domain or page layout, or its rows could be mistaken for real data. Do not do any of those. The fixture must be a neutral local service with invented names.
The parser test is circular. You would be testing your parser against a shape you invented. Skip that part.
The most valuable test uses real data. The one real observation you have is the WAF challenge response (HTTP 202, x-amzn-waf-action: challenge, empty body). Test the stop logic against exactly those observed headers.
2. What to simulate (minimum)

Keep it to what the crawler’s failure paths need:

Challenge: respond with 202, the observed x-amzn-waf-action: challenge header, and an empty body. The crawler must stop, write zero rows, and exit non-zero.
429: one 429 with Retry-After: 2, then 200. Check the crawler waits at least 2 seconds and retries.
Store mismatch: the response names a different store_id from the one requested. The row must not be written, and the search must be marked not measured.
Empty result: a valid response with zero results. This is a real zero, not a failure.
Timeout: one slow response. The crawler must retry, not hang.

Do not simulate: login, session cookies beyond a location cookie, challenge solving, or the real endpoint names or JSON shape. Name every endpoint /fixture/... so nothing can be read as Zepto’s.

Location setting: keep a single POST /fixture/location that sets a store_id. The test is that the crawler records the store_id per row and marks rows not measured if the location fails. Do not invent a real-looking address-to-store lookup.

Units and stock: make units_available null in the fixture. The CSV must write a blank cell, never 0.

3. What the tests prove, and what they do not

The tests can check:

The CSV has exactly the 11 columns in the brief’s order.
Unknown values are blank, not 0 or “no”.
crawled_at is UTC in ISO format with a Z.
Positions run 1..n with no gaps.
The challenge response stops the run with no rows written.
429 waits for Retry-After and then retries.
A store mismatch is rejected.
A kill and restart gives the same CSV as an uninterrupted run.

The tests cannot show:

That Zepto’s endpoints exist or respond the way we assumed.
That the real JSON parses.
That the location setting works on the real site.
That Zepto’s real rate limits or challenge rules match the fixture.
That the crawler is allowed to run against Zepto under its terms.
That any real Zepto data is correct.

Say all of this in the README, in one sentence.

Smallest version that gives most of the value: no server for most tests. Feed the crawler’s validation and CSV writer hand-built rows, and feed the challenge test the real observed headers. Use a local http.server only for the 429, timeout, and challenge HTTP loop. That is about 120 lines and six tests.

4. Labelling rules (all of them)
Location: tests/fixture_zepto_like/ only. Not under zepto/.
Name: FIXTURE_NOT_ZEPTO in the server, its banner, and its module docstring. Do not use the words Zepto, Blinkit, or any real domain in the fixture’s code or responses.
Responses: every JSON body carries "fixture": true and "source": "fixture". Products are named like “FIXTURE protein bar A”. Store ids are FX-....
Output: fixture runs write only to a temp directory. Nothing is written to zepto/zepto_results.csv, and no fixture CSV is committed.
Guard in the crawler: refuse to write to the real output path when --base points at localhost. A fixture run must name its own output path.
Headers: same 11 columns as the real CSV, unchanged. Do not add a source column to the real file. The separation is by location and guard, not by a column.
.gitignore: add tests/out/.
Test output: the test prints “FIXTURE RUN, NOT ZEPTO DATA” before it passes.
5. What to say in the half-page

One short paragraph, roughly:

We wrote a local test fixture (tests/fixture_zepto_like/) with an invented response format. It checks that our crawler stops on a bot challenge, retries rate limits, rejects mismatched stores, and writes the CSV with the right columns. It does not show that Zepto’s endpoints or data format work as we assumed. No fixture output is in zepto_results.csv. Real Part 1 result: no data, because the challenge stopped us before any search response.

The half-page must say the fixture does not prove the real flow works.

6. Smallest scope and priority
Do it after the Part 2 fixes (eval, live guards, coverage). Those matter more to the brief than Part 1 plumbing.
Scope: about 120 lines, six tests, roughly 2 to 3 hours.
Cut: any JSON parsing test, any real-looking names, any multi-endpoint session logic.

