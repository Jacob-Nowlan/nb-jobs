"""Shared HTTP session helpers for polite scraping."""

from __future__ import annotations

import time
from typing import Any

import requests

USER_AGENT = (
    "NB-Job-Scraper-Demo/1.0 "
    "(+https://origin.cursor.com; interview assignment; "
    "contact via repo README; sequential requests only)"
)

DEFAULT_TIMEOUT = 60
DEFAULT_DELAY_SECONDS = 0.5


def build_session() -> requests.Session:
    session = requests.Session()
    session.headers.update(
        {
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,application/json;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-CA,en;q=0.9",
        }
    )
    return session


def polite_get(
    session: requests.Session,
    url: str,
    *,
    delay: float = DEFAULT_DELAY_SECONDS,
    **kwargs: Any,
) -> requests.Response:
    time.sleep(delay)
    kwargs.setdefault("timeout", DEFAULT_TIMEOUT)
    response = session.get(url, **kwargs)
    response.raise_for_status()
    return response


def polite_post(
    session: requests.Session,
    url: str,
    *,
    delay: float = DEFAULT_DELAY_SECONDS,
    **kwargs: Any,
) -> requests.Response:
    time.sleep(delay)
    kwargs.setdefault("timeout", DEFAULT_TIMEOUT)
    response = session.post(url, **kwargs)
    response.raise_for_status()
    return response
