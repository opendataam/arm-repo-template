from datetime import date

from openpyxl import Workbook

from arm_dataset.readers import read_sheets


def test_csv_with_semicolons_and_decimal_commas(tmp_path):
    path = tmp_path / "1.csv"
    path.write_text('\ufeffԳներ;տոկոս\nՑուցանիշ;2023;2024\n"Սնունդ;\nըմպելիք";2,1;0,3\n', encoding="utf-8")
    assert read_sheets(path, "csv")[0].row(3) == {1: "Սնունդ;\nըմպելիք", 2: "2,1", 3: "0,3"}


def test_csv_with_commas(tmp_path):
    path = tmp_path / "1.csv"
    path.write_text("a,2023\nb;c,5\n", encoding="utf-8")
    assert read_sheets(path, "csv")[0].row(2) == {1: "b;c", 2: "5"}


def test_xlsx_keeps_coordinates_types_and_hidden_sheets(tmp_path):
    book = Workbook()
    book.active["C2"], book.active["A4"], book.active["B4"] = 5, date(2024, 1, 31), True
    book.create_sheet("2").sheet_state = "hidden"
    book.save(tmp_path / "1.xlsx")
    first, second = read_sheets(tmp_path / "1.xlsx", "xlsx")
    assert first.cells == {(2, 3): 5.0, (4, 1): "2024-01-31", (4, 2): True}
    assert (first.hidden, second.hidden, second.cells) == (False, True, {})
