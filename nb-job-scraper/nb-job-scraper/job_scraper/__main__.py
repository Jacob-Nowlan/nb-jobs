"""CLI entrypoint: python -m job_scraper --employer gnb|medavie|all"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .csv_writer import upsert_jobs
from .scrapers import scrape_gnb, scrape_medavie


def default_output_path() -> Path:
    return Path(__file__).resolve().parent.parent / "output" / "jobs.csv"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Scrape public NB employer job listings into a deduped CSV."
    )
    parser.add_argument(
        "--employer",
        choices=("gnb", "medavie", "all"),
        default="gnb",
        help="Which source(s) to scrape (default: gnb).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="CSV path (default: ./output/jobs.csv).",
    )
    parser.add_argument(
        "--skip-gnb-details",
        action="store_true",
        help="GNB listing only; skip ASP.NET postbacks for stable detail URLs.",
    )
    parser.add_argument(
        "--medavie-nb-only",
        action="store_true",
        help="Keep Medavie postings that look New Brunswick–related.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    output = args.output or default_output_path()
    records = []

    if args.employer in ("gnb", "all"):
        print("Scraping Government of New Brunswick e-Recruitment…")
        gnb_jobs = scrape_gnb(resolve_details=not args.skip_gnb_details)
        print(f"  collected {len(gnb_jobs)} GNB posting(s)")
        records.extend(gnb_jobs)

    if args.employer in ("medavie", "all"):
        print("Scraping Medavie Workday CXS…")
        medavie_jobs = scrape_medavie(nb_only=args.medavie_nb_only)
        print(f"  collected {len(medavie_jobs)} Medavie posting(s)")
        records.extend(medavie_jobs)

    total, inserted, updated = upsert_jobs(output, records)
    print(
        f"Wrote {output} — {total} row(s) total "
        f"({inserted} inserted, {updated} updated this run)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
