# {{TITLE_RU}}

[English](README.md) | [Հայերեն](README.hy.md) | **Русский**

Воспроизводимый сборщик, архив источников и трёхъязычная база [DuckDB](https://duckdb.org/) с данными, которые публикует {{PUBLISHER_RU}}: <{{SOURCE_URL}}>.

TODO(template): абзац о том, что охватывают данные: темы, годы, периодичность, территории, форматы.

<!-- stats:start -->
<!-- stats:end -->

## Получить данные

База, файлы Parquet и архив источников приложены к каждому [релизу](https://github.com/opendataam/arm-dataset/releases) вместе с `SHA256SUMS`.

```bash
git clone https://github.com/opendataam/arm-dataset.git
cd arm-dataset
make install     # окружение Python 3.12, нужен uv
make download    # data/arm_dataset.duckdb из последнего релиза
```

## Запрос

TODO(template): заменить запросом, который отвечает на типичный вопрос к этим данным.

```sql
SELECT indicator_ru, period_year, value, unit_ru
FROM v_observation_latest
WHERE status = 'value'
ORDER BY indicator_ru, period_year;
```

В `v_observation_latest` одно текущее значение на показатель, территорию, период и единицу; `v_observation` хранит все опубликованные редакции. Значения записаны в опубликованной единице, `value_base` — то же значение в базовой. Всегда отбирайте `status = 'value'` и оставляйте в запросе `unit_code` и `period_type`. Перед выводами прочитайте раздел [качество данных](docs/ru/data_quality.md).

## Сборка

```bash
make all         # каталог, загрузка, сборка, перевод, сборка, документация, тетради, слепок
make build qc    # пересобрать из локальных источников и показать проверки качества
```

Недостающие переводы заполняет локальная модель в [LM Studio](https://lmstudio.ai/), см. [сопровождение](docs/ru/maintenance.md).

## Документация

- [Источники](docs/ru/sources.md): что опубликовано и как собирается
- [База данных](docs/ru/database.md): таблицы, представления, идентификаторы, примеры
- [Качество данных](docs/ru/data_quality.md): проверки, известные проблемы, как читать цифры
- [Сопровождение](docs/ru/maintenance.md): обновление, переводы, новые макеты, релизы
- [Словарь данных](docs/data_dictionary.md) и [перечень источников](docs/ru/inventory.md), создаются автоматически
- [Тетрадь с примерами](docs/ru/examples.ipynb)

## Структура репозитория

- `src/arm_dataset/`: сборщик, парсеры, сборка, перевод, документация, слепки и релизы
- `sql/`: схема, представления и проверки качества
- `data/catalog/`: страницы, документы и файлы с адресами и SHA-256
- `data/raw/`: исходные файлы в том виде, в каком скачаны
- `data/translations/`: память переводов, исправления и глоссарий
- `docs/`: документация и тетради на трёх языках

## Лицензия

- Код (`src/`, `scripts/`, `sql/`, `tests/`, `Makefile` и ячейки кода тетрадей): [MIT](LICENSE).
- Данные и документация (база и её слепки, `data/catalog/`, `data/translations/`, `docs/`): [CC BY 4.0](LICENSE-DATA). Ссылка на источник: {{TITLE_EN}}, Open Data Armenia, <https://github.com/opendataam/arm-dataset>.
- Исходные файлы в `data/raw/` опубликованы издателем ({{PUBLISHER_RU}}) и не подпадают под эти лицензии. Проект не заменяет официальные публикации.
