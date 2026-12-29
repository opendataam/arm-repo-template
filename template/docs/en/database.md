# Database

**English** | [Հայերեն](../hy/database.md) | [Русский](../ru/database.md)

## Layers

| Layer | Tables | Contents |
|---|---|---|
| Sources | `meta_page`, `meta_document`, `meta_file`, `meta_document_file`, `meta_sheet` | pages, documents, files, editions, sheets |
| Source cells | `raw_cell`, `ignored_cell` | every non-empty cell as published; numbers left out, with the reason |
| Dimensions | `dim_indicator`, `dim_unit` | names in three languages |
| Data | `observation` | published values in long format |
| Service | `translation`, `qc_summary`, `meta_language` | translation memory, quality checks, languages |
| Views | `v_observation_latest`, `v_observation`, `v_sources`, `v_translation_required` | what to query |

Every column is described in the [data dictionary](../data_dictionary.md).

## Grain and identifiers

One row of `observation` is one source cell, with its file, sheet, row and column. The same value printed in several files has several rows in `v_observation` and one in `v_observation_latest`. Identifiers are derived from the content (the address, the file, the name of the indicator), so a rebuild does not change them.

TODO(template): tables and rules specific to this dataset: hierarchy and totals, series that change names, territories, classifications.

## Values, units and periods

`value` is stored in the published unit (`unit_code`); `value_base` in the views is converted to `base_unit`. When there is no value, `status` says why: `dash`, `not_available` or `not_applicable`. `period_type` separates `month`, `quarter`, `ytd` (cumulative from January), `year` and `date`; values of different types are never added up.

## Languages

`*_source` keeps the published text; `*_hy`, `*_en` and `*_ru` are the names in the three languages. A missing translation is `NULL`. `translation.method` tells where a translation comes from, and `reviewed` is true only after a check by a person.

## Examples

TODO(template): 3–5 queries that answer real questions, with a sentence on how to read the result.
