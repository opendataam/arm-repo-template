# {{TITLE_EN}}

**English** | [Հայերեն](README.hy.md) | [Русский](README.ru.md)

A reproducible collector, source archive and trilingual [DuckDB](https://duckdb.org/) database of the data published by {{PUBLISHER_EN}} at <{{SOURCE_URL}}>.

TODO(template): one paragraph on what the data covers: topics, years, frequency, territories, formats.

<!-- stats:start -->
<!-- stats:end -->

## Get the data

The database, the Parquet files and the source archive are attached to every [release](https://github.com/opendataam/arm-dataset/releases) with `SHA256SUMS`.

```bash
git clone https://github.com/opendataam/arm-dataset.git
cd arm-dataset
make install     # Python 3.12 environment, needs uv
make download    # data/arm_dataset.duckdb of the latest release
```

## Query

TODO(template): replace with a query that answers a typical question about this data.

```sql
SELECT indicator_en, period_year, value, unit_en
FROM v_observation_latest
WHERE status = 'value'
ORDER BY indicator_en, period_year;
```

`v_observation_latest` has one current value per indicator, territory, period and unit; `v_observation` keeps every published edition. Values are stored in the published unit, `value_base` is the same value in the base unit. Always filter `status = 'value'` and keep `unit_code` and `period_type` in the query. Read [data quality](docs/en/data_quality.md) before drawing conclusions.

## Build

```bash
make all         # catalog, fetch, build, translate, build, docs, notebook, snapshot
make build qc    # rebuild from the local sources and show the quality checks
```

Missing translations are filled by a local model in [LM Studio](https://lmstudio.ai/); see [maintenance](docs/en/maintenance.md).

## Documentation

- [Sources](docs/en/sources.md): what is published and how it is collected
- [Database](docs/en/database.md): tables, views, identifiers, examples
- [Data quality](docs/en/data_quality.md): checks, known problems, how to read the figures
- [Maintenance](docs/en/maintenance.md): updating, translations, new layouts, releases
- [Data dictionary](docs/data_dictionary.md) and [source inventory](docs/en/inventory.md), both generated
- [Notebook with examples](docs/en/examples.ipynb)

## Repository layout

- `src/arm_dataset/`: collector, parsers, build, translation, documentation, snapshots and releases
- `sql/`: schema, views and quality checks
- `data/catalog/`: pages, documents and files with addresses and SHA-256
- `data/raw/`: the source files as downloaded
- `data/translations/`: translation memory, corrections and glossary
- `docs/`: documentation and notebooks in three languages

## License

- Code (`src/`, `scripts/`, `sql/`, `tests/`, `Makefile` and the code cells of the notebooks): [MIT](LICENSE).
- Data and documentation (the database and its snapshots, `data/catalog/`, `data/translations/`, `docs/`): [CC BY 4.0](LICENSE-DATA). Credit: {{TITLE_EN}}, Open Data Armenia, <https://github.com/opendataam/arm-dataset>.
- The source files in `data/raw/` are published by {{PUBLISHER_EN}} and are not covered by these licenses. This project does not replace the official publications.
