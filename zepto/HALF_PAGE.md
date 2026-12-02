# Part 1: Zepto. What we tried, what stopped us

**Result: no Zepto search data.** `zepto_results.csv` has the right columns and no rows. Nothing was hand copied or invented.

**What we did.** Five plain requests on 1 Dec 2026, all over HTTPS with a clear User-Agent: `robots.txt`, the home page (three times: twice early on, and once more about five hours later when we ran `crawl.py` to re-confirm, which saved `raw/preflight_home.json` and gave the same challenge), and one request to `/search?query=paneer`. `crawl.py` makes only the one home-page check.

**What we ran into.**
- *Bot check.* Zepto's CDN (CloudFront with AWS WAF) answered the home page and the search URL with HTTP 202, an empty body and `x-amzn-waf-action: challenge`. A plain client never reaches the app's endpoints. Getting past it needs solving the challenge or evading it. We did not.
- *robots.txt.* It disallows `/search` and `/api/`. **Our one request to the search URL was against that rule.** It was a single check, and we will not repeat it.
- *Rate limits, logins, sessions.* Not reached. We used no account, created no session and sent no more than the five requests above, so we have no rate-limit behaviour to report.
- *Delivery location.* Not tested. On Zepto the address sets the store, so each row needs the store_id its address resolved to. `crawl.py` is written to keep it per row and mark a row not measured if it cannot be confirmed.

**How we would run it daily.** 3 addresses x 10 keywords = 30 searches, one request every 4 seconds (about 2 minutes), backoff on 5xx and timeouts, wait for `Retry-After` on 429, raw response saved per search, `crawled_at` in UTC, hard stop on a challenge or 403. Checks planned for real data (not run): each response carries the store_id of its address, positions run 1..n, no empty brand or price, and a few searches spot checked by eye against the app.

**What we could not get, and why.** Everything: products, brands, sponsored flags, prices, stock, units available. The bot check stopped us before any search endpoint, so we never saw a real response shape and `crawl.py` does not guess one.

**Test fixture, not Zepto.** `tests/fixture_zepto_like/` is a tiny local server with an invented response format, and `tests/test_fixture_zepto_like.py` runs the crawler against it (8 tests, output to a temp folder only). It checks that `crawl.py` stops on the challenge shape we actually saw, waits for `Retry-After` on a 429, retries a timeout, rejects a response for the wrong store, treats an empty result as a real zero, writes the 11 CSV columns with blanks (never 0) for unknown values, resumes after a stop, and refuses to write test output into `zepto_results.csv`. It does **not** show that Zepto's endpoints, JSON, location setting or rate limits work the way we assumed, and none of its rows are Zepto data. The test caught one real bug: `crawl.py` first treated a bare 429 as a bot challenge.

**Synthetic sample, not Zepto data.** Because the real crawl was blocked, `zepto/synthetic/sample_synthetic_part1.csv` holds 237 rows of invented data in the same format, made by `zepto/synthetic/make_sample.py` (seeded random numbers, made-up brands, ids starting `SYN-`, and a `synthetic = yes` column on every row). It only shows the shape of the output. It is not a crawl, was not taken from Zepto or any dataset, and must not be read as Zepto prices, ranks or stock. The real result is still `zepto_results.csv`: headers only.
