# MiniBuyerTracker

[![CI](https://github.com/Hinata4494/MiniBuyerTracker/actions/workflows/ci.yml/badge.svg)](https://github.com/Hinata4494/MiniBuyerTracker/actions/workflows/ci.yml)

Detects when new MGA's Miniverse products are added to Target's website, and shows the results in a small web app.

Two pieces:
- `crawler/` — a Python script that checks Target's [MGA's Miniverse brand page](https://www.target.com/b/mga-s-miniverse/-/N-q643leecnt6) and records any products not seen before, in a local SQLite database (`data/minibuyertracker.db`).
- `web/` — a Next.js app that reads that same database and displays newly-detected products plus the full tracked catalog.

## Why a headless browser (and why stealth)?

Target's product API (`redsky.target.com`) sits behind PerimeterX bot detection, which returns a 403 + captcha. Testing showed this isn't just about IP reputation — even from a residential IP, plain Playwright got blocked because `navigator.webdriver` and other headless-Chromium fingerprints gave it away. Adding [`playwright-stealth`](https://pypi.org/project/playwright-stealth/) (which patches those tells) is what actually gets real responses through. If you still see a `BlockedError`, make sure `playwright-stealth` is installed (`pip install -r requirements.txt` covers it) and that you're not on a heavily flagged network (VPN, corporate proxy, cloud VM).

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium   # one-time browser download
```

## Running the crawler

```bash
python -m crawler
```

This prints a summary (products seen, new products found) and updates `data/minibuyertracker.db`. Safe to run repeatedly — running again immediately with no catalog changes reports 0 new products.

If it fails with a bot-detection error, see "Why a headless browser?" above. If it succeeds but products are missing fields, check `data/last_raw_response.json` (written on the first page of each run) to see Target's actual response shape — the field-extraction logic in `crawler/redsky_client.py` may need adjusting if Target changes their API.

### Running it on a schedule

There's no CI/cloud scheduler for this (GitHub Actions runners are cloud IPs and get blocked the same way described above) — run it periodically from your own machine instead.

`run_crawler.sh` is a cron-friendly wrapper: it pins the working directory, uses the venv's Python by absolute path, ensures `HOME`/`PATH` are sane under cron's bare environment, and appends timestamped output to `logs/crawler.log`. Point your scheduler at it rather than calling `python -m crawler` directly.

To run every morning at 7:00 AM, add this line via `crontab -e`:

```
0 7 * * * /path/to/MiniBuyerTracker/run_crawler.sh
```

Notes:
- Uses the machine's local time; the machine must be **on** when the job is due (cronie doesn't replay missed runs — use a systemd timer with `Persistent=true` if you need catch-up).
- Watch runs with `tail -f logs/crawler.log`.
- On macOS you may need to grant `cron`/`Terminal` Full Disk Access. On Windows, use Task Scheduler pointed at an equivalent command.

## Running the web app

```bash
cd web
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000). It reads directly from `data/minibuyertracker.db`, so run the crawler at least once first.

## Tests

```bash
pytest tests/
```
