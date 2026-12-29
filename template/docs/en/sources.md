# Sources

**English** | [Հայերեն](../hy/sources.md) | [Русский](../ru/sources.md)

## Publisher and pages

The data is published by {{PUBLISHER_EN}}: <{{SOURCE_URL}}>.

TODO(template): the structure of the section, the pages collected, how the links are obtained (HTML, JSON API), what is deliberately not collected and why.

## Files and languages

TODO(template): formats, periods, update frequency, languages of the files, versions of the same table in several languages.

## Collection

`make catalog` archives the pages in `data/raw/pages/` and lists the documents in `data/catalog/documents.json`. `make fetch` downloads them to `data/raw/files/`. The collector names itself in the User-Agent, pauses between requests, repeats only transient errors and asks for a file again only if it has changed.

## Provenance and integrity

Files are stored under the first 16 characters of their SHA-256; the original name and address are in the catalogue. A file is checked by content before it is accepted, and by checksum before every build. A file replaced under the same address becomes a new edition, and a document removed from the site stays in the archive with `is_listed = false`. The [inventory](inventory.md) lists all of them.
