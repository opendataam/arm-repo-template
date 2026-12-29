"""Example layout: a title, a unit, a header row with years and one indicator per row.

    Ազգային հաշիվներ
                        մլն դրամ
    Ցուցանիշ      2023      2024
    Եկամուտներ   100.5     120.0
    Ծախսեր         -        95.0
"""

import re

from ..utils import clean_text
from .common import LayoutError, Parsed, Sheet, find_unit, parse_number


def _year(value) -> int | None:
    match = re.fullmatch(r"((?:19|20)\d{2})(?:\.0)?(?:\s*թ[.․]?)?", clean_text(value) or "")
    return int(match.group(1)) if match else None


def _header(sheet: Sheet) -> tuple[int, dict[int, int]] | None:
    """Row number and {column: year} of the first row whose cells after the first column are all years."""
    for row in sheet.rows:
        cells = {col: value for col, value in sheet.row(row).items() if col > 1}
        years = {col: _year(value) for col, value in cells.items()}
        if years and all(years.values()):
            return row, years
    return None


def matches(sheet: Sheet) -> bool:
    return _header(sheet) is not None


def parse(sheet: Sheet) -> Parsed:
    header_row, years = _header(sheet)
    above = [value for (row, _), value in sorted(sheet.cells.items()) if row < header_row]
    unit = next((code for code in map(find_unit, above) if code), None)
    if unit is None:
        raise LayoutError(f"Sheet {sheet.name!r} does not state its unit")
    result = Parsed("year_table", title=next((clean_text(value) for value in above if isinstance(value, str)), None))
    result.ignored = [(header_row, col, "period header") for col in years]
    for row in (row for row in sheet.rows if row > header_row):
        cells = sheet.row(row)
        label = clean_text(cells.get(1))
        if not label and any(col in years for col in cells):
            raise LayoutError(f"Sheet {sheet.name!r}, row {row}: values without a label")
        for col, year in years.items():
            if col not in cells:
                continue
            value, status = parse_number(cells[col])
            result.observations.append({
                "row_num": row, "col_num": col, "label": label, "period_type": "year", "period_start": f"{year}-01-01",
                "period_end": f"{year}-12-31", "unit_code": unit, "value": value, "status": status,
                "value_text": clean_text(cells[col])})
    if not result.observations:
        raise LayoutError(f"Sheet {sheet.name!r} has a header but no values")
    return result
