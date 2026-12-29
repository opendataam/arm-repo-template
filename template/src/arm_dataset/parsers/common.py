import re
from dataclasses import dataclass, field

from ..utils import clean_text

MONTHS_HY = ("հունվար", "փետրվար", "մարտ", "ապրիլ", "մայիս", "հունիս", "հուլիս", "օգոստոս", "սեպտեմբեր", "հոկտեմբեր",
             "նոյեմբեր", "դեկտեմբեր")
# Armenian wording of a unit -> unit_code of dim_unit. Extend with the wordings of the source.
UNITS = {
    "մլրդ դրամ": "AMD_BN", "մլն դրամ": "AMD_MN", "հազ. դրամ": "AMD_K", "հազար դրամ": "AMD_K", "դրամ": "AMD",
    "տոկոս": "PCT", "%": "PCT", "մարդ": "PERSON", "հատ": "ITEM",
}
MISSING = {"-": "dash", "–": "dash", "—": "dash", "…": "not_available", "...": "not_available", "x": "not_applicable", "х": "not_applicable"}


class LayoutError(ValueError):
    """The sheet does not look like anything the parsers know: a new layout needs a rule, not a guess."""


@dataclass
class Sheet:
    index: int
    name: str
    cells: dict[tuple[int, int], object]
    hidden: bool = False

    def row(self, number: int) -> dict[int, object]:
        return {col: value for (row, col), value in self.cells.items() if row == number}

    @property
    def rows(self) -> list[int]:
        return sorted({row for row, _ in self.cells})


@dataclass
class Parsed:
    parser: str
    title: str | None = None
    # row, col, label, period_type, period_start, period_end, unit_code, value, status, value_text
    observations: list[dict] = field(default_factory=list)
    # Cells with a number that are not observations, with the reason. Every other such cell stops the build.
    ignored: list[tuple[int, int, str]] = field(default_factory=list)


def parse_number(value) -> tuple[float | None, str]:
    """(value, status). A missing-value mark is a status, never a zero; unreadable text raises LayoutError."""
    if isinstance(value, float):
        return value, "value"
    text = clean_text(value)
    if text is None:
        return None, "not_available"
    if text.casefold() in MISSING:
        return None, MISSING[text.casefold()]
    # Spaces are accepted only as thousands separators: "12 345" is one number, "12 34" may be two merged cells.
    if not re.fullmatch(r"[-−]?(\d{1,3}( \d{3})+|\d+)([.,]\d+)?", text):
        raise LayoutError(f"Not a number: {text!r}")
    return float(text.replace(" ", "").replace("−", "-").replace(",", ".")), "value"


def find_unit(text) -> str | None:
    """unit_code named in a title or header; the longest wording wins (`մլն դրամ` before `դրամ`)."""
    text = (clean_text(text) or "").casefold()
    for wording in sorted(UNITS, key=len, reverse=True):
        if wording in text:
            return UNITS[wording]
    return None
