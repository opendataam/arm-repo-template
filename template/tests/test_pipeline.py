import pytest
import requests
from conftest import FILE_URL, PAGE_URL, ROWS, workbook

from arm_dataset import build, catalog, config, docs, fetch, release, snapshot, translations
from arm_dataset.utils import read_json


class Asset:
    """Answer of GitHub for a release file."""

    def __init__(self, content):
        self.content, self.text = content, content.decode("utf-8", errors="replace")

    def raise_for_status(self):
        pass

    def iter_content(self, size):
        yield self.content


def collect(site):
    catalog.crawl(site)
    fetch.download_all(site)


def rows(sql):
    connection = build.open_database()
    try:
        return connection.execute(sql).fetchall()
    finally:
        connection.close()


def test_from_the_site_to_the_release(project, site, monkeypatch):
    collect(site)
    build.build()
    assert rows("SELECT indicator_hy, period_year, value, status, unit_code, value_base FROM v_observation_latest ORDER BY 1, 2") == [
        ("Եկամուտներ", 2023, 100.5, "value", "AMD_MN", 100.5e6), ("Եկամուտներ", 2024, 1120.5, "value", "AMD_MN", 1120.5e6),
        ("Ծախսեր", 2023, None, "dash", "AMD_MN", None), ("Ծախսեր", 2024, 95.0, "value", "AMD_MN", 95e6)]
    assert rows("SELECT status FROM qc_summary WHERE check_name = 'translation_coverage'") == [("WARN",)]

    answers = {"en": "Label", "ru": "Название"}
    assert translations.translate(offline=True) > 0
    assert translations.translate(ask=lambda text, source, target: answers[target]) == 0
    build.build()
    assert rows("SELECT DISTINCT label_en, label_ru FROM dim_indicator") == [("Label", "Название")]
    assert rows("SELECT count(*) FROM translation WHERE reviewed") == [(0,)]
    assert rows("SELECT check_name FROM qc_summary WHERE status <> 'OK'") == []

    docs.generate()
    assert "1,120" not in (project / "README.md").read_text(encoding="utf-8")
    for name in ("README.md", "docs/hy/inventory.md", "docs/data_dictionary.md"):
        assert len((project / name).read_text(encoding="utf-8")) > 200, name

    assert "հաշիվներ%202024.xlsx)" in (project / "docs/en/inventory.md").read_text(encoding="utf-8")

    manifest = snapshot.create_snapshot()
    monkeypatch.setattr(release, "git", lambda *arguments: "" if arguments[0] == "status" else "0" * 40)
    staged = {path.name for path in release.release().iterdir()}
    assert staged == {*release.CONTENTS, "SHA256SUMS", "RELEASE_NOTES.md"}

    with pytest.raises(FileExistsError):
        snapshot.decompress_database()
    snapshot.clean()
    snapshot.decompress_database()
    assert build.sha256_file(config.DUCKDB_PATH) == manifest["database"]["sha256"]

    snapshot.clean()
    release.download(get=lambda url, **kwargs: Asset((config.RELEASE_DIR / url.rsplit("/", 1)[1]).read_bytes()))
    assert build.sha256_file(config.DUCKDB_PATH) == manifest["database"]["sha256"]


def test_unchanged_files_are_not_downloaded_again(project, site):
    collect(site)
    before = read_json(config.CATALOG_DIR / "files.json")
    collect(site)
    assert read_json(config.CATALOG_DIR / "files.json") == before


def test_replaced_file_becomes_a_new_edition(project, site):
    collect(site)
    site.files[FILE_URL] = workbook([*ROWS[:3], ["Եկամուտներ", 101, 130]])
    collect(site)
    build.build()
    assert rows("SELECT edition_no, is_latest FROM meta_document_file ORDER BY 1") == [(1, False), (2, True)]
    assert rows("SELECT value FROM v_observation_latest WHERE period_year = 2024") == [(130.0,)]
    assert rows("SELECT status FROM qc_summary WHERE check_name = 'revised_values'") == [("WARN",)]


def test_removed_document_stays_in_the_database(project, site):
    other = FILE_URL.replace(".xlsx", "2.xlsx")
    site.files[other] = workbook([*ROWS[:3], ["Պարտք", 1, 2]])
    collect(site)
    del site.files[other]
    collect(site)
    build.build()
    assert rows("SELECT count(*) FROM v_observation_latest WHERE indicator_hy = 'Պարտք'") == [(2,)]
    assert rows("SELECT status FROM qc_summary WHERE check_name = 'documents_removed'") == [("WARN",)]


def test_error_page_instead_of_a_file_is_rejected(project, site):
    site.files[FILE_URL] = b"<html>404</html>"
    catalog.crawl(site)
    with pytest.raises(ValueError, match="not a ZIP/OOXML"):
        fetch.download_all(site)
    assert not list(config.FILES_DIR.iterdir())


def test_empty_page_does_not_erase_the_catalogue(project, site):
    collect(site)
    site.files.clear()
    with pytest.raises(RuntimeError, match="previous catalogue is kept"):
        catalog.crawl(site)
    assert len(read_json(config.CATALOG_DIR / "documents.json")) == 1


def test_unexplained_number_stops_the_build_and_keeps_the_database(project, site, monkeypatch):
    collect(site)
    build.build()
    before = config.DUCKDB_PATH.read_bytes()
    monkeypatch.setattr("arm_dataset.parsers.year_table._header", lambda sheet: (3, {2: 2023}))
    with pytest.raises(RuntimeError, match="numeric_cells_accounted"):
        build.build()
    assert config.DUCKDB_PATH.read_bytes() == before


def test_interrupted_translation_keeps_the_finished_part(project, site, monkeypatch):
    collect(site)
    build.build()
    monkeypatch.setattr(config, "LM_STUDIO_WORKERS", 1)
    answers = iter(["Label", "Название"])

    def ask(text, source, target):
        try:
            return next(answers)
        except StopIteration:
            raise requests.ConnectionError from None

    with pytest.raises(RuntimeError, match="LM Studio does not answer"):
        translations.translate(ask=ask)
    assert [record["ru"] for record in translations.read_csv("labels.csv").values()].count("Название") == 1


def test_page_is_requested_once(project, site):
    catalog.crawl(site)
    assert site.requests == [PAGE_URL]
