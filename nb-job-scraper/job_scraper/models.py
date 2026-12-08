"""Shared job record shape."""

from __future__ import annotations

from dataclasses import asdict, dataclass, fields
from typing import Any


CSV_COLUMNS = [
    "employer",
    "title",
    "location",
    "job_url",
    "collected_at",
    "description",
    "published_at",
    "closing_date",
    "competition_number",
    "department",
]


@dataclass
class JobRecord:
    employer: str
    title: str
    location: str
    job_url: str
    collected_at: str
    description: str = ""
    published_at: str = ""
    closing_date: str = ""
    competition_number: str = ""
    department: str = ""

    def to_csv_row(self) -> dict[str, str]:
        data = asdict(self)
        return {column: str(data.get(column) or "") for column in CSV_COLUMNS}

    @classmethod
    def from_mapping(cls, row: dict[str, Any]) -> "JobRecord":
        known = {f.name for f in fields(cls)}
        payload = {key: (row.get(key) or "") for key in known}
        return cls(**payload)
