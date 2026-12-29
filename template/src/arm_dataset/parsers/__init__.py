"""One module per source layout. `parse_sheet` picks the parser by the content of the sheet, never by the file name alone."""

from . import year_table
from .common import LayoutError, Parsed, Sheet

# TODO(template): replace year_table with the parsers of the real source layouts.
PARSERS = (year_table,)


def parse_sheet(sheet: Sheet) -> Parsed:
    for parser in PARSERS:
        if parser.matches(sheet):
            return parser.parse(sheet)
    raise LayoutError(f"No parser recognises sheet {sheet.name!r}")
