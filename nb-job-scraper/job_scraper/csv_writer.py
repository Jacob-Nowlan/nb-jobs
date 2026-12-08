"""CSV upsert helpers keyed by job_url."""

from __future__ import annotations

import csv
from pathlib import Path

from .models import CSV_COLUMNS, JobRecord


def normalize_job_url(url: str) -> str:
    return (url or "").strip()


def load_jobs(path: Path) -> dict[str, JobRecord]:
    if not path.exists():
        return {}
    jobs: dict[str, JobRecord] = {}
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            url = normalize_job_url(row.get("job_url", ""))
            if not url:
                continue
            jobs[url] = JobRecord.from_mapping(row)
    return jobs


def upsert_jobs(path: Path, records: list[JobRecord]) -> tuple[int, int, int]:
    """
    Write this run's records to CSV, keyed by job_url.

    The file is replaced with only the jobs from the current run (so
    `--employer gnb` leaves only GNB rows). Re-running the same command
    updates matching URLs instead of duplicating them.

    Returns (total_rows, inserted, updated).
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    previous = load_jobs(path)

    by_url: dict[str, JobRecord] = {}
    inserted = 0
    updated = 0

    for record in records:
        url = normalize_job_url(record.job_url)
        if not url:
            continue
        record.job_url = url
        if url in previous:
            updated += 1
        elif url not in by_url:
            inserted += 1
        by_url[url] = record

    rows = [by_url[key].to_csv_row() for key in sorted(by_url.keys())]
    try:
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=CSV_COLUMNS)
            writer.writeheader()
            writer.writerows(rows)
    except PermissionError as exc:
        raise PermissionError(
            f"Cannot write {path} — close the CSV in Excel/Cursor and try again."
        ) from exc

    return len(rows), inserted, updated
