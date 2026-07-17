"""Excel I/O — reads MPNs from Sheet1, writes compliance results back."""

import shutil
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from constants import (
    BOM_SHEET_COL_D,
    COLOUR_DEFAULT,
    COLOUR_EXEMPT,
    COLOUR_HEADER,
    COLOUR_NO,
    COLOUR_YES,
    SHEET1_COL_WIDTHS,
    SHEET1_HEADERS,
    SHEET_NAME,
)
from logger import log
from schemas import BomPart, ComplianceResult


# ── Read ──────────────────────────────────────────────────────────────────────

def read_data(xlsx_path: Path) -> list[BomPart]:
    """
    Read Sheet1 (col D = MPN).
    Skips the header row and any row where column D is blank.
    """
    wb = openpyxl.load_workbook(xlsx_path, read_only=True)
    ws = wb[SHEET_NAME]
    parts: list[BomPart] = []

    for idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        mpn = row[BOM_SHEET_COL_D]
        if mpn and str(mpn).strip():
            parts.append(BomPart(
                row_idx      = idx,
                part_number  = row[0],
                description  = row[1],
                manufacturer = row[2],
                mpn          = str(mpn).strip(),
            ))

    wb.close()
    log.info(f"Loaded {len(parts)} parts from {SHEET_NAME}.")
    return parts


# ── Write ─────────────────────────────────────────────────────────────────────

def write_data(xlsx_path: Path, results: list[ComplianceResult], parts: list[BomPart]) -> Path:
    """
    Overwrite Sheet1 with compliance data.
    A .backup.xlsx is created before any modification.
    """
    _backup(xlsx_path)

    wb = openpyxl.load_workbook(xlsx_path)

    # Replace Sheet1 cleanly
    if SHEET_NAME in wb.sheetnames:
        del wb[SHEET_NAME]
    ws = wb.create_sheet(SHEET_NAME, 0)

    _write_header(ws)

    result_map: dict[str, ComplianceResult] = {r.mpn: r for r in results}

    for part in parts:
        res   = result_map.get(part.mpn)
        rohs  = res.rohs  if res else "Not Found"
        reach = res.reach if res else "Not Found"
        note  = res.error if res and res.error else ""

        ws.append([part.part_number, part.description, part.manufacturer,
                   part.mpn, rohs, reach, note])

        last = ws.max_row
        ws.cell(last, 5).fill = _status_fill(rohs)
        ws.cell(last, 6).fill = _status_fill(reach)

    _apply_column_widths(ws)
    ws.freeze_panes = "A2"

    wb.save(xlsx_path)
    log.info(f"Results written to {SHEET_NAME} in {xlsx_path}")
    return xlsx_path


# ── Helpers ───────────────────────────────────────────────────────────────────

def _backup(xlsx_path: Path) -> None:
    backup = xlsx_path.with_suffix(".backup.xlsx")
    shutil.copy2(xlsx_path, backup)
    log.info(f"Backup created: {backup}")


def _write_header(ws) -> None:
    ws.append(SHEET1_HEADERS)
    fill = PatternFill("solid", fgColor=COLOUR_HEADER)
    font = Font(bold=True, color="FFFFFF")
    for cell in ws[1]:
        cell.font      = font
        cell.fill      = fill
        cell.alignment = Alignment(horizontal="center")


def _apply_column_widths(ws) -> None:
    for i, w in enumerate(SHEET1_COL_WIDTHS, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w


def _status_fill(val: str) -> PatternFill:
    v = val.lower()
    if "yes"    in v: colour = COLOUR_YES
    elif "no"   in v: colour = COLOUR_NO
    elif "exempt" in v: colour = COLOUR_EXEMPT
    else:               colour = COLOUR_DEFAULT
    return PatternFill("solid", fgColor=colour)