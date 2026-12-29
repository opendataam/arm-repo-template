from pathlib import Path

NAME = "arm_dataset"
REPOSITORY = "opendataam/arm-dataset"

ROOT = Path(__file__).resolve().parents[2]
SQL_DIR = ROOT / "sql"
DOCS_DIR = ROOT / "docs"
DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PAGES_DIR = RAW_DIR / "pages"
FILES_DIR = RAW_DIR / "files"
CATALOG_DIR = DATA_DIR / "catalog"
TRANSLATIONS_DIR = DATA_DIR / "translations"
PARQUET_DIR = DATA_DIR / "parquet"
RELEASE_DIR = DATA_DIR / "release"
CACHE_DIR = DATA_DIR / "cache"
DUCKDB_PATH = DATA_DIR / f"{NAME}.duckdb"
ZSTD_PATH = DATA_DIR / f"{NAME}.duckdb.zst"

LANGS = ("en", "hy", "ru")
SOURCE_URL = "{{SOURCE_URL}}"
# TODO(template): list every page of the section in every language version of the site.
PAGES = (
    {"page_id": "main_hy", "lang": "hy", "url": SOURCE_URL},
)
FILE_EXTENSIONS = ("xlsx", "xlsm", "xls", "csv", "zip", "pdf", "doc", "docx", "rar", "7z")

USER_AGENT = "arm-dataset-collector/0.1 (open data research; python-requests)"
HTTP_TIMEOUT = 120
HTTP_RETRIES = 4
HTTP_DELAY = 0.5

LM_STUDIO_URL = "http://127.0.0.1:1234/v1"
LM_STUDIO_MODEL = "translategemma-12b-it"
LM_STUDIO_WORKERS = 4  # not more than the parallel slots of the loaded model
