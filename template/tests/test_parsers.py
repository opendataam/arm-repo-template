"""One test for every layout rule, on small synthetic sheets."""

import pytest

from arm_dataset.parsers import LayoutError, Sheet, parse_sheet
from arm_dataset.parsers.common import find_unit, parse_number


def sheet(*rows) -> Sheet:
    return Sheet(1, "1", {(row, col): float(value) if isinstance(value, int) else value
                          for row, values in enumerate(rows, 1) for col, value in enumerate(values, 1) if value is not None})


@pytest.mark.parametrize("source, expected", [
    (12.5, (12.5, "value")), ("12 345,6", (12345.6, "value")), ("-7", (-7.0, "value")), ("−7", (-7.0, "value")),
    ("-", (None, "dash")), ("…", (None, "not_available")), ("x", (None, "not_applicable")), ("0", (0.0, "value"))])
def test_numbers(source, expected):
    assert parse_number(source) == expected


@pytest.mark.parametrize("source", ["12 34", "12.345.678", "1 2", "approx. 5", "12*"])
def test_doubtful_numbers_are_refused(source):
    with pytest.raises(LayoutError):
        parse_number(source)


def test_longest_unit_wins():
    assert find_unit("Ընդամենը, մլն դրամ") == "AMD_MN"
    assert find_unit("դրամ") == "AMD"
    assert find_unit("Ցուցանիշ") is None


def test_year_table():
    parsed = parse_sheet(sheet(["Վերնագիր"], [None, "մլն դրամ"], ["Ցուցանիշ", 2023, "2024 թ."], ["Եկամուտներ", 5, "-"]))
    assert [(record["label"], record["period_end"], record["value"], record["status"]) for record in parsed.observations] == [
        ("Եկամուտներ", "2023-12-31", 5.0, "value"), ("Եկամուտներ", "2024-12-31", None, "dash")]


def test_unknown_layout_is_an_error():
    with pytest.raises(LayoutError, match="No parser"):
        parse_sheet(sheet(["Վերնագիր"], ["Եկամուտներ", "տեքստ"]))


def test_missing_unit_is_an_error():
    with pytest.raises(LayoutError, match="unit"):
        parse_sheet(sheet(["Վերնագիր"], ["Ցուցանիշ", 2023], ["Եկամուտներ", 5]))


def test_value_without_label_is_an_error():
    with pytest.raises(LayoutError, match="without a label"):
        parse_sheet(sheet([None, "մլն դրամ"], ["Ցուցանիշ", 2023], [None, 5]))
