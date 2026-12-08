"""Employer-specific scrapers."""

from .gnb import scrape_gnb
from .medavie import scrape_medavie

__all__ = ["scrape_gnb", "scrape_medavie"]
