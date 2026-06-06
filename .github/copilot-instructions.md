# Copilot / AI assistant instructions for this repo

Purpose
- Help an AI assistant quickly understand and work with this small scraping project that collects Gyeonggi election results.

Big picture
- This repo contains small, procedural Python scripts that fetch election data from the NECKR (info.nec.go.kr) endpoints and output a CSV:
  - `get_town_codes.py` — calls the townCode JSON endpoint to enumerate area codes.
  - `crawl_test.py` — quick single-request test harness that prints status and parsed tables.
  - `crawl_all.py` — main script: posts per-town payloads, parses HTML tables with BeautifulSoup, normalizes numeric columns, and writes `gyeonggi_governor_emd_results.csv`.

Key patterns and conventions
- Network endpoints are hard-coded (see `BASE_URL` and `TOWN_URL` in `crawl_all.py`). Treat these as the single source of truth for requests.
- Data pipeline: town codes -> POST per-town HTML -> parse table rows -> filter rows where `구분 == '계'` and exclude aggregated rows -> convert numeric columns -> compute rates and winner -> concat -> CSV.
- Numeric handling: `clean_num()` removes commas and coerces empty strings to 0 — follow this approach when adding numeric fields.
- Rate/ratio columns are computed in-place (e.g., `추미애득표율`); maintain UTF-8-sig CSV encoding to preserve Korean headers.
- Respect existing rate limiting: `crawl_all.py` uses `time.sleep(0.2)`. Don't remove or shorten without confirming server limits.

Dependencies
- The scripts import `requests`, `pandas`, and `bs4` (BeautifulSoup). There is no requirements file in the repo — if you add or run code, ensure these packages are available.

How to run / debug (examples)
To fetch town codes:
```bash
python3 get_town_codes.py
```
To test the POST/HTML parsing for a single town (fast, safe):
```bash
python3 crawl_test.py
```
To run the full crawl (writes CSV):
```bash
python3 crawl_all.py
```

Debug tips for HTML parsing
- Use `crawl_test.py` to inspect HTML length and `pandas.read_html` results before changing selectors.
- If table parsing fails, add a short dump to see the fragment:
```python
print(r.status_code)
print(r.text[:2000])
```
- The current selector for rows is `#table01 tbody tr` (see `crawl_all.py`) — update carefully if the site HTML changes.

Integration and external considerations
- All data comes from `info.nec.go.kr`. Network access and correct `User-Agent` headers are required.
- Avoid aggressive scraping; keep the existing small delay between requests.

What the AI should do and avoid
- Do: produce small, incremental changes; use `crawl_test.py` to validate HTML parsing before modifying `crawl_all.py`.
- Do: preserve Korean column names and CSV encoding `utf-8-sig` when producing outputs consumed downstream.
- Avoid: rewriting the project into a large framework — this repo is intentionally minimal and script-based.

Files to inspect for examples
- `crawl_all.py` — full end-to-end pipeline and examples of data-cleaning, filtering, and output.
- `crawl_test.py` — how to quickly validate a request and parse HTML with pandas.
- `get_town_codes.py` — shows the JSON endpoint and parameters used to enumerate `townCode` values.

When in doubt, ask the user for:
- Preferred dependency management (add `requirements.txt`?), desired CSV schema changes, and acceptable request rate limits.

If you'd like, I can:
- Add a `requirements.txt` with `requests`, `pandas`, `beautifulsoup4`.
- Add a short README with run instructions and safety notes.

---
Please review and tell me if any sections need more examples or additional repository-specific details.
