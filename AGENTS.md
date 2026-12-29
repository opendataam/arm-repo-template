# Create a data repository from this template

Instruction for AI coding agents. The task "make it from the template" means: collect the data of one publisher or one section of a site into a new repository `arm-<topic>` that has the same structure, commands, database conventions and trilingual documentation as the other [Open Data Armenia](https://github.com/opendataam) repositories.

- `template/` is a working project: collector, parsers, DuckDB build, checks, translation, documentation, snapshots and releases, with tests. Do not rewrite it from scratch; replace the parts that depend on the source.
- `new_repo.py` creates the repository from it.
- [EXAMPLES.md](EXAMPLES.md) says which existing repository has already solved a problem: PDF tables, OCR, JSON APIs, legacy fonts, broken TLS and so on. Look there before writing such code.
- Work only in the new repository. Do not change this template or the neighbouring repositories.

## 1. Look at the source first

Ask the user only for what you cannot find out: the address of the source, and the name of the repository if it is not obvious. Then find out:

1. **Is the data already collected?** Check the neighbouring `arm-*` folders and <https://github.com/opendataam>. If a repository covers the source, say so instead of creating a second one.
2. **What is there?** Pages, languages of the site, number of files, formats, years, how often it is updated.
3. **Where do the links come from?** View the HTML. If it has no links, the site calls a JSON API: find it in the network requests of the page. An API is better than HTML.
4. **What do the files look like?** Open 3–5 files of different years by eye. List the layouts, units, headers, totals, missing-value marks and notes.

Tell the user in a few lines what you found, what the repository will contain and what you leave out. Continue without waiting unless the scope is ambiguous or the volume exceeds a few gigabytes.

## 2. Create the repository

```
python new_repo.py arm-<topic> --source-url <address> \
    --title-en "…" --title-ru "…" --title-hy "…" \
    --publisher-en "the Ministry of …" --publisher-ru "Министерство …" --publisher-hy "ՀՀ … նախարարություն"
```

The name is lower case with hyphens, `arm-` and the topic, with `-stats` or `-reports` when it helps. The package and the database get the same name with underscores: `arm_<topic>`, `data/arm_<topic>.duckdb`. The script prints every `TODO(template)` to fill in.

In the new repository run `git init -b main` (unless it is a clone) and `make install`. Read its `AGENTS.md`: those rules apply from here on. `make test` has two failures at this point, unfinished documentation and remaining `TODO(template)` marks. They disappear at the end.

## 3. Collect

- `config.py`: every page of the section in every language version of the site.
- `catalog.py`: adapt `parse_page`. Keep `document_id` derived from something stable (the address or the identifier of the API).
- `fetch.py` normally needs no changes. It keeps files under their hash, keeps old editions and rejects error pages.

Run `make catalog fetch`. Compare the number of documents with what you see on the site. A second run must download nothing new.

**What goes into git.** `data/raw/` is tracked while it is under 100 MB in total and no file is over 50 MB; otherwise uncomment the line in `.gitignore`. The catalogue and the translations are always tracked. The database, Parquet files and archives never are: they are release files. Do not use Git LFS.

## 4. Parse

- One module per layout in `parsers/`, chosen by the content of the sheet. Delete `year_table.py` if no file looks like it, together with its tests; `test_pipeline.py` then needs a synthetic file of a real layout.
- Read every source cell into `raw_cell`, then interpret it. Every number must become an observation or go to `ignored` with a reason: the check `numeric_cells_accounted` enforces it.
- An unknown header, unit or number is a `LayoutError`. Never guess, never skip silently.
- Keep the published value, unit and wording. No scaling, no rounding, no corrected misprints, no gaps filled.
- Separate monthly, quarterly, cumulative (`ytd`) and annual values, and states on a date. Read the period from the header, not from the file name.
- Write a test with a small synthetic sheet for every rule.

Adapt the schema to the data. Statistics fit `observation`; lists, registers and events need tables of their own (`<subject>`, `dim_<subject>`), also with the source coordinates as the key. Keep these names, which other projects rely on:

| Name | Purpose |
|---|---|
| `meta_page`, `meta_document`, `meta_file`, `meta_sheet`, `meta_language` | provenance |
| `raw_*` | source content without interpretation |
| `dim_*` | dimensions; names in `*_hy`, `*_en`, `*_ru` |
| `translation`, `qc_summary` | translation memory, results of the checks |
| `v_*` | views for users; `v_sources`, `v_observation`, `v_observation_latest` |

**Territories.** Marzes, communities, cities and districts of Yerevan get the codes of [arm-territories](https://github.com/opendataam/arm-territories) (`AM-LO`, `AM-ER.district.kentron`) in `territory_code`. Do not invent codes. A name that does not match is listed in a check, not dropped.

**Totals and hierarchy.** Mark totals and parents (`is_total`, `parent_indicator_id`), so that a user does not add a total to its parts. Do not link rows of different files by a similar label alone.

## 5. Check

Run `make build qc`. The standard checks are in `sql/qc.sql`; add those the data allows:

- parts add up to the printed total, months to the year, shares to 100%;
- values are inside a plausible range, and a series has no jump by a factor of 1000 (a wrong unit);
- the periods have no unexpected gaps;
- the figures agree with another repository that has the same indicator.

`ERROR` means the build is wrong. `WARN` is a property of the source and is explained in the documentation. Then compare at least 10 values with the source files by eye, from different years and layouts, and put 5–10 of them into `test_known_values` in `tests/test_database.py`.

## 6. Translate

Armenian, English and Russian are equal: every name, title and document exists in all three.

1. Take the publisher's own translations where the site has them (`method = official`).
2. `make translate` uses the local LM Studio. If it is not running and you cannot start it, run `make translate OFFLINE=1` and fill the empty fields of `labels.csv` yourself with `method = assistant`.
3. Read the result against `data/translations/GLOSSARY.md`. Small models fail on short labels: they invent questions, write «драхма» for the dram and drop negations. Put corrections in `overrides.csv`.
4. Never write `reviewed = true`: only a person does.

Names of people and companies are transliterated, not translated. Run `make build qc` again: `translation_coverage` must be `OK`.

## 7. Document

Fill in every `TODO(template)` in `README*.md` and `docs/{en,hy,ru}/`. Write the English text first, then the same content in Russian and Armenian.

- Write what a user of the data needs: what the figures mean, where they mislead, which view to query. Example queries must run and return something meaningful.
- Do not type counts by hand. `make docs` writes them into the README files, the inventory and the data dictionary.
- Extend the notebooks in `scripts/generate_notebooks.py` with 10–15 code cells and 4–6 charts on real questions, then run `make notebooks-generate notebook`.

## 8. Finish

```
make docs notebooks-generate notebook
make lint test
make snapshot
```

The repository is done when all of this is true:

- [ ] `make lint` and `make test` pass without failures, and with the database built nothing is skipped;
- [ ] `make qc` shows no `ERROR`, and every `WARN` is explained in `docs/*/data_quality.md`;
- [ ] a second `make catalog fetch` changes only the dates, and `make build` works without the network;
- [ ] at least 10 values were compared with the source by eye;
- [ ] no `TODO(template)` is left, and the three languages say the same;
- [ ] no secrets, personal data, logs or databases among the files to commit (`git status`);
- [ ] `CHANGELOG.md` describes the first version.

Report to the user: what is collected (documents, period, observations), what is not and why, the warnings, the doubtful places, the translations nobody has reviewed. Do not call something checked if you have not checked it.

**Only when the user asks:** committing, creating the GitHub repository, pushing, `make release` and publishing the release, adding links to `arm-territories`, publishing on data.opendata.am.

## Mistakes already made in the existing repositories

- `all: build translate build` in a Makefile runs `build` once, and the translations never reach the database. The template calls `$(MAKE)` recursively. The command line has the same trap: run `make build`, `make translate` and `make build` as three commands.
- Two numbers glued together in one PDF cell (`12 34`) were read as one number. `parse_number` refuses doubtful spaces.
- A missing value stored as 0 distorts every sum and average. Use `status`.
- Values printed again in later files were counted twice. Users start from `v_observation_latest`.
- Machine translations in `overrides.csv` were marked as reviewed by a person. `reviewed` is now a separate field, false by default.
- Substring search for keywords marked «աճ» (growth) inside unrelated words. Match whole words or word beginnings.
- Archived files with long Armenian names exceeded the 260-character limit of Windows paths. Files are named by hash.
- Certificate verification was switched off for a site that did not send its full chain. Repair the chain instead; see [EXAMPLES.md](EXAMPLES.md).
- The working `.duckdb` file was committed to git and had to be removed later.
- Figures typed into the README went out of date after the next update. They are generated now.
