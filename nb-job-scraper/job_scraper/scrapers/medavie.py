"""Medavie Workday CXS public jobs API scraper."""

from __future__ import annotations

from datetime import datetime, timezone
from urllib.parse import urljoin

from ..http import build_session, polite_post
from ..models import JobRecord

CXS_URL = "https://medaviehs.wd10.myworkdayjobs.com/wday/cxs/medaviehs/Medavie_External/jobs"
JOB_BOARD_BASE = "https://medaviehs.wd10.myworkdayjobs.com/en-US/Medavie_External"
EMPLOYER_NAME = "Medavie"
PAGE_SIZE = 20


def _is_nb_location(location: str, external_path: str) -> bool:
    text = f"{location} {external_path}".lower()
    markers = (
        "new brunswick",
        "nouveau-brunswick",
        "/nb-",
        "/new-brunswick",
        " moncton",
        "fredericton",
        "saint john",
        "miramichi",
        "bathurst",
        "edmundston",
    )
    return any(marker in text for marker in markers)


def scrape_medavie(*, nb_only: bool = False) -> list[JobRecord]:
    """
    Paginate Medavie's public Workday CXS jobs endpoint.

    Set nb_only=True to keep postings that look New Brunswick–related by
    location text or job path. Default keeps the full public board (Canada-wide)
    so demo counts match the Workday total.
    """
    collected_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    session = build_session()
    session.headers["Content-Type"] = "application/json"
    session.headers["Accept"] = "application/json"

    records: list[JobRecord] = []
    offset = 0
    total = None

    while total is None or offset < total:
        body = {
            "appliedFacets": {},
            "limit": PAGE_SIZE,
            "offset": offset,
            "searchText": "",
        }
        response = polite_post(session, CXS_URL, json=body, delay=0.4 if offset else 0)
        payload = response.json()
        if total is None:
            total = int(payload.get("total") or 0)
        postings = payload.get("jobPostings") or []
        if not postings:
            break

        for posting in postings:
            external_path = posting.get("externalPath") or ""
            location = posting.get("locationsText") or ""
            if nb_only and not _is_nb_location(location, external_path):
                continue
            job_url = urljoin(JOB_BOARD_BASE + "/", external_path.lstrip("/"))
            if external_path.startswith("/"):
                job_url = JOB_BOARD_BASE + external_path
            bullet = posting.get("bulletFields") or []
            competition = bullet[0] if bullet else ""
            records.append(
                JobRecord(
                    employer=EMPLOYER_NAME,
                    title=(posting.get("title") or "").strip(),
                    location=location.strip(),
                    job_url=job_url,
                    collected_at=collected_at,
                    published_at=(posting.get("postedOn") or "").strip(),
                    competition_number=str(competition).strip(),
                )
            )

        offset += PAGE_SIZE
        if offset > total + PAGE_SIZE:
            break

    return records
