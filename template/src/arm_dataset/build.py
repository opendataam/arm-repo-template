"""Step 3: build the database from the local sources only.

The database is assembled in a temporary file and replaces the previous one only when no check reports an error.
"""

import logging
import re
from itertools import islice

import duckdb

from . import config
from .parsers import LayoutError, parse_sheet
from .readers import read_sheets
from .translations import source_language, translated, translation_map
from .utils import clean_text, read_json, sha256_file, stable_id

log = logging.getLogger(__name__)
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z.]{2,}")
UNITS = (
    # unit_code, hy, en, ru, base_unit, multiplier
    ("AMD", "դրամ", "AMD", "драмов", "AMD", 1),
    ("AMD_K", "հազ. դրամ", "thousand AMD", "тыс. драмов", "AMD", 1e3),
    ("AMD_MN", "մլն դրամ", "million AMD", "млн драмов", "AMD", 1e6),
    ("AMD_BN", "մլրդ դրամ", "billion AMD", "млрд драмов", "AMD", 1e9),
    ("PCT", "տոկոս", "percent", "процентов", "PCT", 1),
    ("PERSON", "մարդ", "persons", "человек", "PERSON", 1),
    ("ITEM", "հատ", "items", "единиц", "ITEM", 1),
)


def insert(connection, table: str, records, batch_size: int = 2000) -> None:
    """Insert dictionaries by column name; columns missing from a record become NULL, unknown keys are ignored."""
    columns = [row[0] for row in connection.execute(f"DESCRIBE {table}").fetchall()]
    iterator = iter(records)
    while batch := list(islice(iterator, batch_size)):
        row = "(" + ", ".join("?" for _ in columns) + ")"
        connection.execute(f"INSERT INTO {table} VALUES {', '.join(row for _ in batch)}",
                           [record.get(column) for record in batch for column in columns])


def trilingual(records: dict, text, prefix: str) -> dict:
    return {f"{prefix}_{lang}": translated(records, text, lang) for lang in ("hy", "en", "ru")}


def load_catalog(connection, translations) -> list[dict]:
    pages = read_json(config.CATALOG_DIR / "pages.json", [])
    documents = read_json(config.CATALOG_DIR / "documents.json", [])
    files = read_json(config.CATALOG_DIR / "files.json", [])
    if not (pages and documents and files):
        raise RuntimeError("The catalogue is empty; run `make catalog` and `make fetch` first")
    insert(connection, "meta_language", [{"lang": "hy", "name_en": "Armenian", "name_native": "Հայերեն"},
                                         {"lang": "en", "name_en": "English", "name_native": "English"},
                                         {"lang": "ru", "name_en": "Russian", "name_native": "Русский"}])
    insert(connection, "meta_page", [{**page, **trilingual(translations, page["title"], "title")} for page in pages])
    insert(connection, "meta_document", [{**document, "title_source": document["title"],
                                          **trilingual(translations, document["title"], "title")} for document in documents])
    insert(connection, "meta_file", files)
    insert(connection, "meta_document_file", [
        {"document_id": document["document_id"], "file_id": file_id, "edition_no": number,
         "is_latest": number == len(document["file_ids"])}
        for document in documents for number, file_id in enumerate(document["file_ids"], 1)])
    return files


def process_file(connection, file: dict, translations, indicators: dict) -> None:
    path = config.ROOT / file["local_path"]
    if sha256_file(path) != file["sha256"]:
        raise ValueError(f"{file['local_path']} differs from the checksum in the catalogue")
    for sheet in read_sheets(path, file["ext"]):
        key = {"file_id": file["file_id"], "sheet_index": sheet.index}
        insert(connection, "raw_cell", (
            {**key, "row_num": row, "col_num": col, "value_text": None if isinstance(value, float) else EMAIL.sub("[e-mail removed]", str(value)),
             "value_number": value if isinstance(value, float) else None} for (row, col), value in sheet.cells.items()))
        sheet_record = {**key, "sheet_name": sheet.name, "is_hidden": sheet.hidden, "n_cells": len(sheet.cells)}
        if not sheet.cells:
            insert(connection, "meta_sheet", [{**sheet_record, "parser": "empty"}])
            continue
        try:
            parsed = parse_sheet(sheet)
        except LayoutError as error:
            raise LayoutError(f"{file['local_path']}, sheet {sheet.index} ({sheet.name}): {error}") from error
        insert(connection, "meta_sheet", [{**sheet_record, "parser": parsed.parser, "title_source": parsed.title,
                                           **trilingual(translations, parsed.title, "title")}])
        observations = []
        for record in parsed.observations:
            indicator_id = stable_id("ind", clean_text(record["label"]).casefold())
            indicators.setdefault(indicator_id, record["label"])
            observations.append({**key, **record, "indicator_id": indicator_id})
        insert(connection, "observation", observations)
        insert(connection, "ignored_cell", [{**key, "row_num": row, "col_num": col, "reason": reason}
                                            for row, col, reason in parsed.ignored])


def run_sql(connection, name: str) -> None:
    connection.execute((config.SQL_DIR / name).read_text(encoding="utf-8"))


def build() -> None:
    temporary = config.DATA_DIR / f"{config.NAME}.building.duckdb"
    temporary.unlink(missing_ok=True)
    translations = translation_map()
    connection = duckdb.connect(str(temporary))
    try:
        run_sql(connection, "schema.sql")
        files = load_catalog(connection, translations)
        insert(connection, "dim_unit", [dict(zip(("unit_code", "name_hy", "name_en", "name_ru", "base_unit", "multiplier"), unit))
                                        for unit in UNITS])
        indicators = {}
        for index, file in enumerate(files, 1):
            process_file(connection, file, translations, indicators)
            log.info("[%d/%d] parsed %s", index, len(files), file["local_path"])
        insert(connection, "dim_indicator", [
            {"indicator_id": key, "label_source": label, "source_lang": source_language(label), **trilingual(translations, label, "label")}
            for key, label in sorted(indicators.items())])
        insert(connection, "translation", [
            {**record, "reviewed": record.get("reviewed") == "true"} for _, record in sorted(translations.items())])
        run_sql(connection, "views.sql")
        run_sql(connection, "qc.sql")
        errors = connection.execute("SELECT check_name, details FROM qc_summary WHERE status = 'ERROR' ORDER BY 1").fetchall()
        n_observations = connection.execute("SELECT count(*) FROM observation").fetchone()[0]
    except Exception:
        connection.close()
        temporary.unlink(missing_ok=True)
        raise
    connection.close()
    if errors:
        # The temporary file stays for the investigation; the previous database is untouched.
        raise RuntimeError(f"Quality checks failed, see {temporary}: " + "; ".join(f"{name}: {details}" for name, details in errors))
    temporary.replace(config.DUCKDB_PATH)
    log.info("Built %s: %d files, %d indicators, %d observations", config.DUCKDB_PATH, len(files), len(indicators), n_observations)


def open_database() -> duckdb.DuckDBPyConnection:
    if not config.DUCKDB_PATH.exists():
        raise FileNotFoundError(f"{config.DUCKDB_PATH} does not exist; run `make build` or `make download`")
    return duckdb.connect(str(config.DUCKDB_PATH), read_only=True)


def print_qc() -> None:
    connection = open_database()
    rows = connection.execute("""SELECT status, check_name, details FROM qc_summary
        ORDER BY CASE status WHEN 'ERROR' THEN 0 WHEN 'WARN' THEN 1 ELSE 2 END, check_name""").fetchall()
    connection.close()
    for status, name, details in rows:
        print(f"{status:5} {name:26} {details}")
