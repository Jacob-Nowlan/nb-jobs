# Automated Job Vacancy Extraction (NB)

Small working demonstration: automatically pull job postings from a New Brunswick employer career page into a structured CSV — **no manual copy/paste**.

Code lives in [`nb-job-scraper/`](nb-job-scraper/).

## Expected outcome (how this demo meets it)

| # | Expected outcome | How this demo does it |
| --- | --- | --- |
| 1 | Access an employer’s career page | Opens the public GNB e-Recruitment page ([ere.gnb.ca](https://ere.gnb.ca/competition.aspx)) |
| 2 | Automatically identify and extract job information | Parses the listings table (title, location, link, dates, etc.) |
| 3 | Organize and save in a structured format | Writes rows to `nb-job-scraper/output/jobs.csv` |
| 4 | Run again without manually copying/entering data | Re-run the same command; matching jobs update by URL (no duplicate rows, no hand entry) |

**Primary demo source:** Government of New Brunswick  
**Optional second source:** Medavie (public Workday jobs API) — use `--employer all --medavie-nb-only` if you want both

### Fields collected

| Required | Extra (when available) |
| --- | --- |
| Employer name | Job description |
| Job title | Publication / posted date |
| Job location | Closing date |
| Direct link to the posting | Competition / requisition number |
| Date the info was collected | Department |

## How to run

### 1. Go into the project folder

```powershell
cd nb-job-scraper
```

### 2. First time setup

**Windows (PowerShell)**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**macOS / Linux**

```bash
cd nb-job-scraper
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Run the demo (GNB)

Use the venv’s Python (avoids `No module named 'bs4'` if the venv isn’t activated):

```powershell
.\.venv\Scripts\python.exe -m job_scraper --employer gnb
```

Or activate first, then use plain `python`:

```powershell
.\.venv\Scripts\Activate.ps1
python -m job_scraper --employer gnb
```

Takes about **1.5–2 minutes** (polite one-by-one detail requests).

Then open `output/jobs.csv` in Excel (or any spreadsheet app).  
If columns look cut off: select all → double-click a column edge to autofit.  
A sample screenshot is in [`nb-job-scraper/ExampleCSVOutput.png`](nb-job-scraper/ExampleCSVOutput.png).

**Windows tip:** close the CSV (and Excel) before running again so the file isn’t locked.

### Optional commands

```powershell
# Medavie only (NB-looking postings)
.\.venv\Scripts\python.exe -m job_scraper --employer medavie --medavie-nb-only

# Both employers (GNB + Medavie NB-looking)
.\.venv\Scripts\python.exe -m job_scraper --employer all --medavie-nb-only

# Faster GNB (listing only, skip detail pages — seconds, not minutes)
.\.venv\Scripts\python.exe -m job_scraper --employer gnb --skip-gnb-details
```

The CSV contains only what you just scraped (`gnb` → GNB only; `medavie` → Medavie only; `all` → both).

## Live demo script

1. Show the public career page: https://ere.gnb.ca/competition.aspx  
2. In terminal: `cd nb-job-scraper`  
3. Run: `.\.venv\Scripts\python.exe -m job_scraper --employer gnb` (wait ~1.5–2 minutes)  
4. Open `output/jobs.csv` — point out structured columns (employer, title, location, link, collected date)  
5. **Close** the CSV, run the **same command** again  
6. Reopen the CSV — same postings, updated `collected_at`, **no duplicates**, nothing typed by hand  

That covers all four expected-outcome steps.

## Approach (short)

- **GNB:** scrape the public HTML job listing table; follow each posting for a stable link and description where possible  
- **Medavie (optional):** call their public Workday jobs JSON endpoint  
- **Storage:** CSV rewritten each run for the employer(s) you selected; re-runs update by `job_url` instead of duplicating  
- Requests are sequential and polite (short delay + clear User-Agent)

## Notes / limits

- Simple end-to-end demo — no UI, no scheduling, not a production system  
- Only public career pages / APIs  
- Without `--medavie-nb-only`, Medavie results are Canada-wide; with the flag they are filtered to NB-looking locations  
- Full GNB scrape takes about 1.5–2 minutes because each posting is fetched politely one at a time  
- Without `--skip-gnb-details`, GNB also follows each listing to capture a stable link + description  

## Possible next steps

- More NB employers  
- Schedule a daily run  
- Filter by location / keyword  
- Email or Slack when new jobs appear  
