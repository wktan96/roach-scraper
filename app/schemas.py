"""Data models for the RoHS / REACH collector."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class BomPart:
    """A single row read from Sheet1 of the BOM workbook."""
    row_idx:      int
    part_number:  str | None = None
    description:  str | None = None
    manufacturer: str | None = None
    mpn:          str = None  # Manufacturer Part Number — the search key


@dataclass
class ComplianceResult:
    """Scraped compliance data for one MPN."""
    mpn:   str
    rohs:  str = "Not Found"
    reach: str = "Not Found"
    error: str | None = None

    @property
    def ok(self) -> bool:
        return self.error is None