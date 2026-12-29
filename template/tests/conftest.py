"""A synthetic source site: the whole pipeline runs in a temporary directory without the network."""

import io
from pathlib import Path

import duckdb
import pytest
from openpyxl import Workbook

from arm_dataset import config

PAGE_URL = "https://example.test/stat/"
FILE_URL = "https://example.test/files/հաշիվներ 2024.xlsx"
ROWS = [["Ազգային հաշիվներ"], [None, None, "մլն դրամ"], ["Ցուցանիշ", 2023, 2024], ["Եկամուտներ", 100.5, "1 120,5"], ["Ծախսեր", "-", 95]]


def workbook(rows) -> bytes:
    book = Workbook()
    for row in rows:
        book.active.append(row)
    stream = io.BytesIO()
    book.save(stream)
    return stream.getvalue()


class Response:
    def __init__(self, content=b"", status_code=200, headers=None):
        self.content, self.status_code, self.headers = content, status_code, headers or {}


class FakeSite:
    """Stands in for http.Client; answers 304 when the ETag is current."""

    def __init__(self):
        self.files = {FILE_URL: workbook(ROWS)}
        self.requests = []

    def get(self, url, etag=None, last_modified=None, **kwargs):
        self.requests.append(url)
        if url == PAGE_URL:
            links = "".join(f'<li><a href="{address}">Ազգային հաշիվներ</a></li>' for address in self.files)
            return Response(f"<html><head><title>Վիճակագրություն</title></head><body>{links}</body></html>".encode())
        content = self.files[url]
        current = f'"{hash(content)}"'
        return Response(status_code=304) if etag == current else Response(content, headers={"ETag": current})


@pytest.fixture
def site():
    return FakeSite()


@pytest.fixture
def project(tmp_path, monkeypatch):
    """The paths of config moved to a temporary directory; code and SQL stay in the repository."""
    root = config.ROOT
    for name, value in list(vars(config).items()):
        if isinstance(value, Path) and name != "SQL_DIR":
            monkeypatch.setattr(config, name, tmp_path / value.relative_to(root))
    monkeypatch.setattr(config, "PAGES", ({"page_id": "main_hy", "lang": "hy", "url": PAGE_URL},))
    config.DATA_DIR.mkdir()
    for readme in ("README.md", "README.hy.md", "README.ru.md"):
        (tmp_path / readme).write_text("<!-- stats:start -->\n<!-- stats:end -->\n", encoding="utf-8")
    return tmp_path


@pytest.fixture(scope="session")
def database():
    """The real database of the repository, when it is built."""
    if not config.DUCKDB_PATH.exists():
        pytest.skip(f"{config.DUCKDB_PATH.name} is not built")
    connection = duckdb.connect(str(config.DUCKDB_PATH), read_only=True)
    yield connection
    connection.close()
