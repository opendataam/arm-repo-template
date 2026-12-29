"""Spreadsheets as plain cells, without any interpretation: one reader for XLSX, XLS and CSV."""

import csv
import io
from datetime import date, datetime
from pathlib import Path

from .parsers.common import Sheet


def _value(value):
    """str, float, bool, ISO date text or None."""
    if isinstance(value, datetime):
        return value.isoformat(sep=" ") if value.time() != datetime.min.time() else value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, int) and not isinstance(value, bool):
        return float(value)
    if isinstance(value, (str, float, bool)) or value is None:
        return value
    return str(value)


def _cells(rows) -> dict[tuple[int, int], object]:
    cells = {}
    for row_num, row in enumerate(rows, 1):
        for col_num, raw in enumerate(row, 1):
            value = _value(raw)
            if value is not None and value != "":
                cells[row_num, col_num] = value
    return cells


def read_xlsx(path: Path) -> list[Sheet]:
    from openpyxl import load_workbook
    # Not read_only: that mode trusts the sheet dimensions stored in the file, which are often wrong.
    workbook = load_workbook(path, data_only=True)
    return [Sheet(index, sheet.title, _cells(sheet.iter_rows(values_only=True)), hidden=sheet.sheet_state != "visible")
            for index, sheet in enumerate(workbook.worksheets, 1)]


def read_xls(path: Path) -> list[Sheet]:
    import xlrd
    workbook = xlrd.open_workbook(path)

    def value(cell):
        if cell.ctype == xlrd.XL_CELL_DATE:
            return xlrd.xldate_as_datetime(cell.value, workbook.datemode)
        if cell.ctype == xlrd.XL_CELL_BOOLEAN:
            return bool(cell.value)
        if cell.ctype == xlrd.XL_CELL_ERROR:
            return xlrd.error_text_from_code.get(cell.value, "#ERROR")
        return None if cell.ctype in (xlrd.XL_CELL_EMPTY, xlrd.XL_CELL_BLANK) else cell.value

    return [Sheet(index, sheet.name, _cells([value(cell) for cell in sheet.row(row)] for row in range(sheet.nrows)),
                  hidden=sheet.visibility != 0) for index, sheet in enumerate(workbook.sheets(), 1)]


def read_csv(path: Path) -> list[Sheet]:
    text = path.read_text(encoding="utf-8-sig")
    # csv.Sniffer fails on "2,1;0,3". A comma is the delimiter only when most lines have neither tabs nor semicolons.
    lines = [line for line in text.splitlines()[:50] if line.strip()]
    delimiter = next((mark for mark in "\t;" if sum(mark in line for line in lines) * 2 > len(lines)), ",")
    return [Sheet(1, "csv", _cells(csv.reader(io.StringIO(text, newline=""), delimiter=delimiter)))]


READERS = {"xlsx": read_xlsx, "xlsm": read_xlsx, "xls": read_xls, "csv": read_csv}


def read_sheets(path: Path, ext: str) -> list[Sheet]:
    if ext not in READERS:
        raise ValueError(f"No reader for .{ext} files ({path.name}); see EXAMPLES.md of arm-repo-template for ready ones")
    return READERS[ext](path)
