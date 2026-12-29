"""Step 1: archive the source pages and list every document link they contain."""

import logging
from urllib.parse import unquote, urljoin, urlsplit

from lxml import html

from . import config
from .http import Client
from .utils import clean_text, read_json, sha256_bytes, stable_id, utc_now, write_json

log = logging.getLogger(__name__)


def file_extension(url: str) -> str | None:
    extension = unquote(urlsplit(url).path).rsplit(".", 1)[-1].lower()
    return extension if extension in config.FILE_EXTENSIONS else None


def parse_page(raw: bytes, url: str) -> dict:
    """Title and document links of one page, in page order and without repeated addresses."""
    # TODO(template): adapt to the site. A Vue/React page has no links in its HTML: find the JSON API it calls.
    tree = html.fromstring(raw.decode("utf-8", errors="replace"))
    links = {}
    for node in tree.xpath("//a[@href]"):
        address = urljoin(url, node.get("href").strip())
        extension = file_extension(address)
        if extension and address not in links:
            links[address] = {"url": address, "title": clean_text(node.text_content()), "ext": extension,
                              "original_filename": unquote(urlsplit(address).path).rsplit("/", 1)[-1]}
    return {"title": clean_text(" ".join(tree.xpath("//title/text()"))), "links": list(links.values())}


def crawl(client: Client | None = None) -> list[dict]:
    client = client or Client()
    now = utc_now()
    previous = {record["document_id"]: record for record in read_json(config.CATALOG_DIR / "documents.json", [])}
    pages, documents = [], {}
    for page in config.PAGES:
        raw = client.get(page["url"]).content
        path = config.PAGES_DIR / f"{page['page_id']}.html"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        info = parse_page(raw, page["url"])
        pages.append({**page, "title": info["title"], "fetched_at": now, "sha256": sha256_bytes(raw),
                      "local_path": path.relative_to(config.ROOT).as_posix(), "n_links": len(info["links"])})
        for link in info["links"]:
            document_id = stable_id("doc", link["url"])
            if document_id in documents:
                continue
            old = previous.get(document_id, {})
            documents[document_id] = {
                "document_id": document_id, "page_id": page["page_id"], "lang": page["lang"], **link,
                "is_listed": True, "first_seen_at": old.get("first_seen_at", now), "last_seen_at": now,
                "file_ids": old.get("file_ids", []), "etag": old.get("etag"), "last_modified": old.get("last_modified")}
        log.info("%s: %d document links", page["page_id"], len(info["links"]))
    if not documents:
        raise RuntimeError("No document links were found: the site has changed; the previous catalogue is kept")
    # A document removed from the site stays in the catalogue: its archived files are still part of the data.
    for document_id, old in previous.items():
        if document_id not in documents:
            documents[document_id] = {**old, "is_listed": False}
            log.warning("No longer listed on the site: %s", old["url"])
    records = [documents[key] for key in sorted(documents)]
    write_json(config.CATALOG_DIR / "pages.json", pages)
    write_json(config.CATALOG_DIR / "documents.json", records)
    log.info("Catalogued %d pages and %d documents", len(pages), len(records))
    return records
