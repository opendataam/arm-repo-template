# Data quality

**English** | [Հայերեն](../hy/data_quality.md) | [Русский](../ru/data_quality.md)

Every build runs `sql/qc.sql` and stores the results in `qc_summary` (`make qc`). `ERROR` keeps the previous database in place; `WARN` is a property of the source and is explained below.

## Checks

| Check | What it verifies |
|---|---|
| `source_files`, `documents_downloaded` | the collection is not empty and every document has a file |
| `numeric_cells_accounted` | every number of the source is an observation or is left out with a reason |
| `values_match_source` | numeric values equal the source cell |
| `status_and_value`, `periods`, `references` | statuses, periods, indicators and units are valid |
| `repeated_keys` | one sheet does not give two values for one indicator and period |
| `revised_values` | values that differ between publications |
| `documents_removed`, `hidden_sheets` | documents gone from the site, sheets hidden by the publisher |
| `translation_coverage` | every name exists in three languages |
| `personal_data` | no e-mail addresses in the database |

## Warnings of the current build

TODO(template): every `WARN` with the number of cases, the cause and what a reader should do about it.

## Known problems of the source

TODO(template): changes of methodology, breaks in series, incomplete periods, differences from other publishers, misprints (kept as published).

## Checking a value by hand

Find the value in `v_observation`: it has `source_url`, `sheet_name`, `row_num` and `col_num`. Open the file and compare it with that cell.
