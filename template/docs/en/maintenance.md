# Maintenance

**English** | [Հայերեն](../hy/maintenance.md) | [Русский](../ru/maintenance.md)

## Updating the data

```bash
make catalog fetch       # new and changed files
make build               # fails on an unknown layout and leaves the previous database in place
make translate           # only missing texts, with LM Studio
make build qc            # final database and its checks
make docs notebook test
make snapshot
```

`make all` runs the whole sequence without the tests. TODO(template): how often the source is updated and what usually changes.

## Translations

`make translate` sends missing texts to the local LM Studio server (`lms server start`, model `translategemma-12b-it`) and stores the answers in `data/translations/labels.csv`. Answers in the wrong script, questions and repeated prompts are rejected and the field stays empty. `make translate OFFLINE=1` only adds the missing texts to the file. Corrections go to `data/translations/overrides.csv`; the rules are in [GLOSSARY.md](../../data/translations/GLOSSARY.md).

## New layouts

`LayoutError` names the file and the sheet. Look at the sheet, add the narrowest rule or a new module to `src/arm_dataset/parsers/`, and a test with a small synthetic sheet to `tests/test_parsers.py`. A number that is not data (a row number, a year) goes to `ignored` with a reason. Then rebuild the whole database and compare several values with the source.

## Schema

Tables are in `sql/schema.sql`, views in `sql/views.sql`, checks in `sql/qc.sql`. Migrations are not needed: the database is always rebuilt. Other projects read the `v_` views, so a removed or renamed column belongs in `CHANGELOG.md`.

## Releases

```bash
make snapshot            # Parquet files and the compressed database, both verified
make release             # files, checksums and notes in data/release/
```

`make release` needs a committed tree and prints the `gh release create` command. The tag is `data-YYYY-MM-DD`, the date of the collection.
