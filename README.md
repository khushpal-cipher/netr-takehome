# Peakfuel: search visibility monitor for quick-commerce

Peakfuel watches how often a brand shows up on the first screen of quick-commerce search results, flags what is likely behind a drop, and lets you ask questions about the data in plain English.

It was built as a take-home for [Netr](https://trynetr.com) against a mock quick-commerce platform ("QuickShelf"), plus an attempt at collecting real Zepto search data. Everything runs on Python 3.10+ with the standard library only. Nothing to install.

**Live demo:** https://netr-takehome-bice.vercel.app (synthetic data from the mock platform; the ask-box runs in offline mode there)

## What it does

- **Collects** search results for every store x keyword x day (2,016 searches over 14 days) from the platform's API, and survives crashes, rate limits and bad responses.
- **Checks its own data.** Each search is marked fully measured, top-8 only, or not measured. Anything not measured is excluded, never counted as zero.
- **Reports** one headline ("organic visibility is down X pts, likely causes ..."), organic and sponsored share against the prior 7 days, a 14 day trend, where ground was lost by keyword and store, which competitor ads took slots, and which products are out of stock.
- **Answers questions** in an ask-box. A model writes one read-only SQL query, the answer is built from the returned rows, and out-of-scope questions are refused.

## How it works

```
 mock platform API
        |
   crawler (peakfuel/crawl.py)      restart-safe, validates every response
        |
   SQLite (searches, pages, results, crawl_events)
        |
   checks (peakfuel/checks.py)      coverage, partial searches, duplicate stores
        |
   metrics (peakfuel/metrics.py)    shares, trends, competitor ads, stock alerts
      /          \
 web page      ask-box (peakfuel/ask.py)
 (peakfuel/web.py)   read-only SQL, answer checked against rows
```

| Part | File | Role |
| --- | --- | --- |
| Crawler | `peakfuel/crawl.py` | Fetches pages with retries and backoff; job state lives in the database, so `kill -9` and re-run resumes |
| Storage | `peakfuel/db.py` | SQLite schema and the read-only views the ask-box may query |
| Trust checks | `peakfuel/checks.py` | Coverage gate (90%), partial and missing searches, duplicate store detection |
| Metrics | `peakfuel/metrics.py` | Organic and sponsored share, trend, competitor ads, out-of-stock alerts |
| Web page | `peakfuel/web.py` | The report page and the ask-box form |
| Ask-box | `peakfuel/ask.py` | Model-written SELECT on a locked-down connection, offline rule-based fallback |

## Tech stack

- Python 3.10+, standard library only (`sqlite3`, `http.server`, `urllib`, `unittest`)
- SQLite for storage
- Optional LLM for the ask-box: Anthropic, OpenAI, Groq, Gemini, NVIDIA or any OpenAI-compatible endpoint
- Vercel (free tier) for the demo deploy

## Quick start

```bash
python quickshelf_mock.py &                      # Jai's fake platform (copy it from his folder into this directory; not included here), http://127.0.0.1:8765
python -m peakfuel.crawl --workers 16 --rate 10  # about 12 minutes; safe to kill (Ctrl+C or kill -9) and re-run, it resumes
python -m peakfuel.checks                        # prints the trust report (what was and was not measured)
python -m peakfuel.web --port 8080               # the page + ask-box at http://127.0.0.1:8080
```
Ask-box key: it reads the model key from the environment. Set `ASK_PROVIDER` to `anthropic` (default, `ANTHROPIC_API_KEY`), `openai` (`OPENAI_API_KEY`), `groq` (`GROQ_API_KEY`), `gemini` (`GEMINI_API_KEY`) or `nvidia` (`NVIDIA_API_KEY`), and always set `ASK_MODEL` (we never guess a model id; with a key but no `ASK_MODEL` it runs offline). `ASK_BASE_URL` points any OpenAI-compatible endpoint at it. Example: `ASK_PROVIDER=groq ASK_MODEL=openai/gpt-oss-120b GROQ_API_KEY=... python tests/eval_askbox.py`. With no key it runs an offline rule-based router so everything still works, and the answer says which mode was used.

Tests: `python -m unittest discover -s tests` (units), `python tests/test_resume.py` (kill -9 test, log in `tests/resume_test_log.txt`), `python tests/eval_askbox.py` (ask-box eval; needs a crawled `peakfuel.db` in the current folder or `PEAKFUEL_DB=path`, so run the crawl first, about 12 minutes).

## Project layout

```
peakfuel/            crawler, storage, checks, metrics, web page, ask-box
tests/               unit tests, kill -9 resume test, ask-box eval, Zepto-like fixture server
zepto/               Zepto crawler attempt, method note, synthetic CSV sample
api/, vercel.json    Vercel demo deploy
deploy/              read-only copy of the crawl used by the demo
ai-chat-logs/        planning and audit chats with Claude
```

## Results at a glance

- Crawler: kill -9 after 4 s and restart gives the same data hash as an uninterrupted run, with no duplicate rows.
- Ask-box, offline router: 29/29 answerable and 8/8 refusals on the development set; 8/8 and 6/6 on the held-out set.
- Ask-box, live model (Groq `openai/gpt-oss-120b`, one run, 1 Dec 2026): 28/30 lines on the development set, 5/8 answerable on the held-out set, all refusals correct. It did not reach the 90% bar on held-out questions; details below.
- Zepto data collection: blocked by Zepto's bot check, so the real CSV has headers only. See `zepto/HALF_PAGE.md`.

## Components in detail
1. **Crawler** (`peakfuel/crawl.py`). One search = store x keyword x day, 2,016 of them. State lives only in SQLite. Each page is saved with its result rows in one transaction, so `kill -9` leaves whole pages only. On restart it continues each unfinished search from its next missing page. Handles: 429 (waits `Retry-After`), 500/502, 5 second timeout (the mock stalls 8 s on one store), and quiet failures. A response is kept only if it proves itself: `total` present, same store/keyword/day/page we asked for, result count equals what `total` implies, positions in order, `has_next` agrees with `total`. That catches the empty-200 failures and the store that silently answers as a different store. Tested: kill -9 after 4 s, restart, the data hash equals an uninterrupted run, no duplicate rows.
2. **Storage** (SQLite file). `searches` (job state), `pages` (raw JSON kept), `results`, `crawl_events`. The ask-box's SQL reads only the views `snapshots` and `top8` (plus `keywords` and `stores`) on a read-only connection. The page and the stock list are computed in Python from the raw tables, not from those views alone.
3. **Checks** (`peakfuel/checks.py`). Each search is `full`, `top8` (page 1 fine, a later page failed: top-8 numbers are valid, deeper ranks unknown) or not measured. Not measured is excluded, never zero. A search with `total` 0 is a real "no results" (Pune / matcha powder) and is listed separately. Duplicate store detection: S07 has the same coordinates and the same top results (product and sponsored flag) as S03, so it would double count Indiranagar; it is dropped once, in the views. The page refuses to show numbers if coverage is under 90% (one gate, `checks.MIN_COVERAGE`, used by the trust flag, the page and the headline day). Coverage is reported two ways: first page measured (top-8 numbers valid) and every page measured. Partial searches are listed as top-8 only, not as not measured.
4. **The page** (`peakfuel/web.py`). One message at the top ("organic visibility is down X pts, likely causes ..."), a trust line, organic and sponsored first-screen share against the prior 7 days, a 14 day trend, where we lost ground by keyword and by store, which competitor's ads took slots and since when, and Peakfuel products that are out of stock.
5. **Ask-box** (`peakfuel/ask.py`). The model only writes one SELECT. It runs on a read-only connection whose authorizer lets it read only `snapshots`, `top8`, `keywords` and `stores` (the first two are views over the raw tables). Raw tables, `sqlite_master`, pragmas, ATTACH and writes are blocked; `tests/test_units.py` tries each. The answer is built from the returned rows, and in live mode every number in the model's wording must appear in the rows or we show the raw rows instead. Out of scope questions (revenue, forecasts, other platforms, dates outside 1-14 Nov) are refused.
   **How we know answers are right:** `tests/eval_askbox.py` computes the expected numbers in plain Python straight from the raw `results` table, not from the views, then compares. Offline mode: 6/6 answerable match, 4/4 refusals. **What was run:** the offline router (6/6 answerable, 4/4 refusals here; 29/29 answerable and 8/8 refusals on the development set, re-run 2 Dec 2026) and, on 1 Dec 2026, the live model path once on one model (Groq `openai/gpt-oss-120b`): development set 28/30 lines with refusals 8/8, held-out set 5/8 answerable with refusals 6/6 (see "Live ask-box result" below and `tests/live_eval_log.txt`, `tests/live_heldout_log.txt`). **What was not run:** any other model or provider, repeat runs, and live competitor, stock or ranking questions. Run `python tests/eval_askbox.py` with your own key to check it; the pass bar is 90% on answerable and 100% on refusals, and the live model did not reach it on the held-out set.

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
No charts library, no login on the page, no per-product price tracking (price is stored, not analysed), no revenue or sales (not in the data), no alerting, no tests of the page HTML. Part 1 has no real data (see `zepto/HALF_PAGE.md`). `zepto/synthetic/` holds a clearly labelled SYNTHETIC sample of the CSV format, generated because the crawl was blocked; it is not Zepto data.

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
Model: Groq free tier, `openai/gpt-oss-120b`, run on 1 Dec 2026. Ground truth is computed in plain Python from the raw tables. A share counts as right if it is within 0.11 percentage points of the truth, as a percent or as a fraction of 1 (the checker accepts both units).

- **Development set** (29 distinct answerable questions, 8 refusals). The first live run scored 21/30; the model returned slot counts, not shares. We then told the prompt which columns to return, and a fresh full re-run scored **28 of the 30 lines (27/29 distinct questions, one question was listed twice and is now removed), refusals 8/8** (`tests/live_eval_log.txt`). Because the prompt was changed after seeing these questions, this is a development score, not evidence that it generalises. The offline router's 30/30 is also a development score: it was written around these question shapes.
- **Misses on the development set.** "Visibility for peanut butter yesterday": the model gave 30.7% organic and 5.7% sponsored; the truth is 31.8% and 1.1%. "Visibility for granola on 2026-11-09": the model returned no rows and said the day was not measured, but it was (truth 29.5% organic). A wrong "not measured" is worse than a wrong number.
- **Held-out set** (8 answerable, 6 refusals, written after the above; `tests/live_heldout_log.txt`): first and only scored run **5/8 answerable, 6/6 refusals**. Misses: one wrong value (oats yesterday in Bengaluru, 10.4/2.1 vs 12.5/6.2) and two answers with no rows. Re-asking one of them later gave the right answer, so the model is not repeatable at temperature 0. The offline router first failed the held-out question "what will our visibility be tomorrow?"; we fixed that refusal rule before the live held-out run, and it is now 8/8 and 6/6 offline.
- **What this does not cover.** The answerable questions are one template (organic and sponsored share for a keyword, day or city). We did not test competitor, stock or ranking questions live. One model, one run each, 14 to 30 questions: treat it as evidence of how the ask-box behaves, not as proof of accuracy. Out-of-scope, out-of-window and filtered-stock questions are refused in code before the model, so those refusals do not depend on the model.
- **Known open issues** we did not fix: the checks and the page use two slightly different coverage definitions (zero-result searches count as measured in `checks`, not in the volume-weighted `metrics`); `since` in the stock list is the earliest of the last four out-of-stock sightings; `numbers_ok` only catches invented numbers.

## Zepto crawler test fixture (not Zepto)
`tests/fixture_zepto_like/server.py` is a local test server with an invented format (endpoints `/fixture/...`, bodies marked `"fixture": true`, products named `FIXTURE ...`). `python tests/test_fixture_zepto_like.py` runs 8 crawler tests against it: challenge stop, 429 with `Retry-After`, timeout retry, wrong-store rejection, empty result, CSV columns and blanks, resume, and a guard that refuses to write test output to `zepto/zepto_results.csv`. It does not prove that Zepto's real endpoints, JSON, location setting or rate limits work as assumed, and no fixture output is in the real CSV (which still has headers only).

## Demo deploy (Vercel)
`api/index.py` and `vercel.json` serve the same page and ask-box on Vercel's free tier. It reads a read-only copy of the crawl (`deploy/1-peakfuel_demo.db`: results, searches and views, with the saved raw page bodies removed to keep it small; the data is the output of Jai's mock platform, all synthetic). No model key is set there, so the deployed ask-box runs in offline rule-based mode and says so in each answer. The live-model scores above come from local runs only. No secrets are in the repo.
