"""Government of New Brunswick e-Recruitment scraper."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from html import unescape
from typing import Iterable
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from ..http import build_session, polite_get, polite_post
from ..models import JobRecord

LISTING_URL = "https://ere.gnb.ca/competition.aspx"
EMPLOYER_NAME = "Government of New Brunswick"
POSTBACK_RE = re.compile(
    r"__doPostBack\(\s*['\"]([^'\"]+)['\"]\s*,\s*['\"]([^'\"]*)['\"]\s*\)",
    re.IGNORECASE,
)


def _form_payload(soup: BeautifulSoup) -> dict[str, str]:
    form = soup.find("form", id="frm") or soup.find("form")
    if form is None:
        raise RuntimeError("GNB listing page has no form")
    payload: dict[str, str] = {}
    for inp in form.find_all("input"):
        name = inp.get("name")
        if not name:
            continue
        payload[name] = inp.get("value") or ""
    return payload


def _parse_listing_rows(soup: BeautifulSoup) -> list[dict[str, str]]:
    table = soup.find("table", id="dgCompetition")
    if table is None:
        raise RuntimeError("GNB listing table #dgCompetition not found")

    rows: list[dict[str, str]] = []
    for tr in table.find_all("tr")[1:]:
        cells = tr.find_all("td")
        if len(cells) < 5:
            continue
        anchor = cells[0].find("a")
        title = (anchor.get_text(" ", strip=True) if anchor else cells[0].get_text(" ", strip=True))
        href = unescape(anchor.get("href", "")) if anchor else ""
        match = POSTBACK_RE.search(href.replace("&#39;", "'"))
        event_target = match.group(1) if match else ""
        rows.append(
            {
                "title": title,
                "competition_number": cells[1].get_text(" ", strip=True),
                "department": cells[2].get_text(" ", strip=True),
                "location": cells[3].get_text(" ", strip=True),
                "closing_date": cells[4].get_text(" ", strip=True),
                "event_target": event_target,
            }
        )
    return rows


def _synthetic_url(competition_number: str, title: str) -> str:
    key = re.sub(r"\s+", "-", (competition_number or title).strip()) or "unknown"
    return f"{LISTING_URL}#competition={key}"


def _resolve_detail(
    session,
    listing_html: str,
    event_target: str,
) -> tuple[str, str]:
    """POST a listing row postback; return (job_url, description)."""
    soup = BeautifulSoup(listing_html, "html.parser")
    payload = _form_payload(soup)
    payload["__EVENTTARGET"] = event_target
    payload["__EVENTARGUMENT"] = ""
    response = polite_post(session, LISTING_URL, data=payload)
    detail = BeautifulSoup(response.text, "html.parser")
    hl_direct = detail.find(id="hlDirect")
    job_url = ""
    if hl_direct and hl_direct.get("href"):
        job_url = urljoin("https://www.ere.gnb.ca/", hl_direct["href"])
    description_el = detail.find(id="lblCompDetail")
    description = description_el.get_text(" ", strip=True) if description_el else ""
    return job_url, description


def scrape_gnb(*, resolve_details: bool = True) -> list[JobRecord]:
    """
    Scrape open competitions from GNB e-Recruitment.

    Listing fields come from the static HTML table. When resolve_details is True
    (default), each row is posted once to capture the stable compno URL and a
    short description. On postback failure the scraper falls back to a synthetic
    listing URL keyed by competition number.
    """
    collected_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    session = build_session()
    listing_response = polite_get(session, LISTING_URL, delay=0)
    listing_html = listing_response.text
    listing_rows = _parse_listing_rows(BeautifulSoup(listing_html, "html.parser"))

    records: list[JobRecord] = []
    for row in listing_rows:
        job_url = ""
        description = ""
        if resolve_details and row.get("event_target"):
            try:
                job_url, description = _resolve_detail(
                    session, listing_html, row["event_target"]
                )
            except Exception as exc:  # noqa: BLE001 - demo fallback path
                print(f"  ! GNB detail postback failed for {row['title']!r}: {exc}")

        if not job_url:
            job_url = _synthetic_url(row["competition_number"], row["title"])

        records.append(
            JobRecord(
                employer=EMPLOYER_NAME,
                title=row["title"],
                location=row["location"],
                job_url=job_url,
                collected_at=collected_at,
                description=description,
                closing_date=row["closing_date"],
                competition_number=row["competition_number"],
                department=row["department"],
            )
        )
    return records


def iter_titles(records: Iterable[JobRecord]) -> list[str]:
    return [record.title for record in records]
