"""Create docs/{en,hy,ru}/examples.ipynb: shared code, texts in three languages. Run `make notebook` afterwards."""

from pathlib import Path

import nbformat

ROOT = Path(__file__).resolve().parents[1]
# TODO(template): add sections on the questions this dataset answers (10-15 code cells, 4-6 charts), in all three languages.
TEXT = {
    "en": {
        "title": "# {{TITLE_EN}}: examples\n\nAll queries run against `data/arm_dataset.duckdb` in read-only mode. See [database](database.md), "
                 "[data quality](data_quality.md) and the [data dictionary](../data_dictionary.md).",
        "sources": "## Sources\n\n`v_sources` lists every edition of every document with its address and checksum.",
        "series": "## Time series\n\n`v_observation_latest` keeps one current value per indicator, territory, period and unit. "
                  "Always look at `unit_code` and `period_type`, and filter `status = 'value'`.",
        "quality": "## Quality checks\n\n`WARN` marks a property of the source, explained in [data quality](data_quality.md).",
        "lineage": "## From a value to the source cell\n\nEvery observation keeps the file, sheet, row and column it was read from.",
    },
    "hy": {
        "title": "# {{TITLE_HY}}․ օրինակներ\n\nԲոլոր հարցումները կատարվում են `data/arm_dataset.duckdb` բազայի նկատմամբ՝ միայն ընթերցման ռեժիմով։ "
                 "Տե՛ս [տվյալների բազա](database.md), [տվյալների որակ](data_quality.md) և [տվյալների բառարան](../data_dictionary.md)։",
        "sources": "## Աղբյուրներ\n\n`v_sources`-ը ներկայացնում է յուրաքանչյուր փաստաթղթի բոլոր խմբագրությունները՝ հասցեով և ստուգիչ գումարով։",
        "series": "## Ժամանակային շարքեր\n\n`v_observation_latest`-ը պահում է մեկ ընթացիկ արժեք յուրաքանչյուր ցուցանիշի, տարածքի, "
                  "ժամանակաշրջանի և միավորի համար։ Միշտ ստուգեք `unit_code` և `period_type` դաշտերը և զտեք `status = 'value'` պայմանով։",
        "quality": "## Որակի ստուգումներ\n\n`WARN`-ը նշում է աղբյուրի առանձնահատկություն, որը բացատրված է [տվյալների որակ](data_quality.md) բաժնում։",
        "lineage": "## Արժեքից մինչև սկզբնական բջիջ\n\nՅուրաքանչյուր դիտարկում պահում է այն ֆայլը, թերթը, տողը և սյունակը, որտեղից կարդացվել է։",
    },
    "ru": {
        "title": "# {{TITLE_RU}}: примеры\n\nВсе запросы выполняются к `data/arm_dataset.duckdb` в режиме только чтения. См. [описание базы](database.md), "
                 "[качество данных](data_quality.md) и [словарь данных](../data_dictionary.md).",
        "sources": "## Источники\n\n`v_sources` перечисляет все редакции каждого документа с адресом и контрольной суммой.",
        "series": "## Временные ряды\n\n`v_observation_latest` хранит одно текущее значение на показатель, территорию, период и единицу. "
                  "Всегда проверяйте `unit_code` и `period_type` и отбирайте `status = 'value'`.",
        "quality": "## Проверки качества\n\n`WARN` отмечает особенность источника, она объяснена в разделе [качество данных](data_quality.md).",
        "lineage": "## От значения к исходной ячейке\n\nКаждое наблюдение хранит файл, лист, строку и столбец, из которых оно прочитано.",
    },
}
SETUP = """\
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt

DATABASE = next(path for path in (Path("data/arm_dataset.duckdb"), Path("../../data/arm_dataset.duckdb")) if path.exists())
con = duckdb.connect(str(DATABASE), read_only=True)


def query(sql, parameters=None):
    return con.execute(sql, parameters or []).df()"""
SOURCES = "query('SELECT original_filename, title_{lang}, ext, n_sheets, n_observations, edition_no FROM v_sources ORDER BY 1, 6')"
SERIES = """\
series = query('''
    SELECT indicator_{lang} AS indicator, unit_{lang} AS unit, period_end, value
    FROM v_observation_latest
    WHERE status = 'value' AND indicator_id = (
        SELECT indicator_id FROM v_observation_latest WHERE status = 'value' GROUP BY 1 ORDER BY count(*) DESC, 1 LIMIT 1)
    ORDER BY period_end
''')
fig, ax = plt.subplots(figsize=(9, 4))
for unit, part in series.groupby("unit"):
    ax.plot(part["period_end"], part["value"], marker="o", label=unit)
ax.set_title(series["indicator"].iloc[0])
ax.legend()
fig.tight_layout()
plt.show()
series"""
QUALITY = "query('SELECT check_name, status, details FROM qc_summary ORDER BY status DESC, check_name')"
LINEAGE = """\
query('''
    SELECT o.indicator_{lang}, o.period_end, o.value, o.unit_code, o.sheet_name, o.row_num, o.col_num,
           c.value_text, c.value_number, o.source_url
    FROM v_observation_latest o JOIN raw_cell c USING (file_id, sheet_index, row_num, col_num)
    ORDER BY o.period_end DESC, o.indicator_id LIMIT 5
''')"""


def build_notebook(lang: str):
    text = TEXT[lang]
    cells = [nbformat.v4.new_markdown_cell(text["title"]), nbformat.v4.new_code_cell(SETUP)]
    for section, code in (("sources", SOURCES), ("series", SERIES), ("quality", QUALITY), ("lineage", LINEAGE)):
        cells += [nbformat.v4.new_markdown_cell(text[section]), nbformat.v4.new_code_cell(code.replace("{lang}", lang))]
    cells.append(nbformat.v4.new_code_cell("con.close()"))
    for number, cell in enumerate(cells):
        cell["id"] = f"cell-{number:02d}"  # stable ids keep the git diff readable
    notebook = nbformat.v4.new_notebook(cells=cells)
    notebook.metadata["language_info"] = {"name": "python"}
    return notebook


if __name__ == "__main__":
    for language in TEXT:
        path = ROOT / "docs" / language / "examples.ipynb"
        nbformat.write(build_notebook(language), path)
        print(path)
