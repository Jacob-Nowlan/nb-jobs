# Automated Job Vacancy Extraction (NB)

Small working demo for the practical assignment: automatically pull job postings from New Brunswick employer career pages into a CSV — no manual copy/paste.

## What I built

I chose **two** public employer career sources:

1. **Government of New Brunswick** — [ere.gnb.ca](https://ere.gnb.ca/competition.aspx) (primary)
2. **Medavie** — public Workday job board API (optional second source)

A Python script visits those pages, extracts job info, and saves it to `output/jobs.csv`.

### Fields collected

| Required | Extra (when available) |
| --- | --- |
| Employer name | Job description |
| Job title | Publication / posted date |
| Job location | Closing date |
| Direct link to the posting | Competition / requisition number |
| Date the info was collected | Department |

### How it meets the expected outcome

1. Accesses the employer career page (or public jobs API)
2. Automatically finds and extracts job information
3. Saves everything in a structured CSV spreadsheet
4. Can be run again — same jobs are updated, not duplicated (matched by job URL)

## How to run

### Project folder

After cloning this repo, go into the project folder first:

```powershell
cd nb-job-scraper
```

All setup and run commands below must be run from that folder.

### First time setup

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

### Run it

```powershell
# Government of New Brunswick (main demo)
python -m job_scraper --employer gnb

# Medavie only
python -m job_scraper --employer medavie

# Both
python -m job_scraper --employer all
```

Open `output/jobs.csv` in Excel (or any spreadsheet app). If columns look cut off, select all and double-click a column edge to autofit.

**Windows tip:** close the CSV before running again so the file isn’t locked (`Permission denied`).

### Live demo (manual)

1. `cd` into `nb-job-scraper` and activate `.venv`
2. Run `python -m job_scraper --employer gnb`
3. Open `output/jobs.csv` and show the extracted jobs
4. **Close** the CSV
5. Run the same command again
6. Reopen the CSV — same jobs, new `collected_at` times, **no duplicate rows**

## Approach (short)

- **GNB:** scrape the public HTML job listing table; follow each posting for a stable link and description where possible
- **Medavie:** call their public Workday jobs JSON endpoint
- **Storage:** one CSV file; on each run, upsert by `job_url` so repeats don’t create duplicates
- Requests are sequential and polite (short delay + clear User-Agent)

## Notes / limits

- Simple end-to-end demo — no UI, no scheduling, not a production system
- Only public career pages / APIs
- Medavie postings can be Canada-wide; use `--medavie-nb-only` to keep New Brunswick–looking results
- Optional faster GNB mode (listing only): `--skip-gnb-details`

## Possible next steps

- More NB employers
- Schedule a daily run
- Filter by location / keyword
- Email or Slack when new jobs appear
