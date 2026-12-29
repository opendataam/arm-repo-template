# {{TITLE_HY}}

[English](README.md) | **Հայերեն** | [Русский](README.ru.md)

Վերարտադրվող հավաքագրող, աղբյուրների արխիվ և եռալեզու [DuckDB](https://duckdb.org/) տվյալների բազա՝ հետևյալ հրապարակողի տվյալներով՝ {{PUBLISHER_HY}}, <{{SOURCE_URL}}>։

TODO(template): մեկ պարբերություն տվյալների ընդգրկման մասին՝ թեմաներ, տարիներ, պարբերականություն, տարածքներ, ձևաչափեր։

<!-- stats:start -->
<!-- stats:end -->

## Ստանալ տվյալները

Բազան, Parquet ֆայլերը և աղբյուրների արխիվը կցված են յուրաքանչյուր [թողարկմանը](https://github.com/opendataam/arm-dataset/releases)՝ `SHA256SUMS`-ի հետ միասին։

```bash
git clone https://github.com/opendataam/arm-dataset.git
cd arm-dataset
make install     # Python 3.12 միջավայր, պահանջվում է uv
make download    # data/arm_dataset.duckdb վերջին թողարկումից
```

## Հարցում

TODO(template): փոխարինել այս տվյալներին բնորոշ հարցի պատասխանող հարցումով։

```sql
SELECT indicator_hy, period_year, value, unit_hy
FROM v_observation_latest
WHERE status = 'value'
ORDER BY indicator_hy, period_year;
```

`v_observation_latest`-ում կա մեկ ընթացիկ արժեք յուրաքանչյուր ցուցանիշի, տարածքի, ժամանակաշրջանի և միավորի համար, իսկ `v_observation`-ը պահում է հրապարակված բոլոր խմբագրությունները։ Արժեքները պահվում են հրապարակված միավորով, `value_base`-ը նույն արժեքն է հիմնական միավորով։ Միշտ զտեք `status = 'value'` պայմանով և հարցման մեջ պահեք `unit_code` և `period_type` դաշտերը։ Եզրակացություններ անելուց առաջ կարդացեք [տվյալների որակ](docs/hy/data_quality.md) բաժինը։

## Կառուցում

```bash
make all         # կատալոգ, ներբեռնում, բազա, թարգմանություն, բազա, փաստաթղթեր, նոթբուքեր, արխիվ
make build qc    # վերակառուցել տեղային աղբյուրներից և ցույց տալ որակի ստուգումները
```

Բացակայող թարգմանությունները լրացնում է տեղային մոդելը [LM Studio](https://lmstudio.ai/)-ում, տե՛ս [սպասարկում](docs/hy/maintenance.md)։

## Փաստաթղթավորում

- [Աղբյուրներ](docs/hy/sources.md)՝ ինչ է հրապարակված և ինչպես է հավաքվում
- [Տվյալների բազա](docs/hy/database.md)՝ աղյուսակներ, տեսքեր, նույնականացուցիչներ, օրինակներ
- [Տվյալների որակ](docs/hy/data_quality.md)՝ ստուգումներ, հայտնի խնդիրներ, ինչպես կարդալ թվերը
- [Սպասարկում](docs/hy/maintenance.md)՝ թարմացում, թարգմանություններ, նոր դասավորություններ, թողարկումներ
- [Տվյալների բառարան](docs/data_dictionary.md) և [աղբյուրների ցանկ](docs/hy/inventory.md)՝ ստեղծվում են ավտոմատ
- [Օրինակների նոթբուք](docs/hy/examples.ipynb)

## Պահոցի կառուցվածք

- `src/arm_dataset/`՝ հավաքագրող, վերլուծիչներ, կառուցում, թարգմանություն, փաստաթղթեր, արխիվներ և թողարկումներ
- `sql/`՝ սխեմա, տեսքեր և որակի ստուգումներ
- `data/catalog/`՝ էջեր, փաստաթղթեր և ֆայլեր՝ հասցեներով և SHA-256 գումարներով
- `data/raw/`՝ սկզբնական ֆայլերը՝ ներբեռնված տեսքով
- `data/translations/`՝ թարգմանչական հիշողություն, ուղղումներ և բառարան
- `docs/`՝ փաստաթղթեր և նոթբուքեր երեք լեզվով

## Լիցենզիա

- Կոդը (`src/`, `scripts/`, `sql/`, `tests/`, `Makefile` և նոթբուքների կոդի բջիջները)՝ [MIT](LICENSE)։
- Տվյալները և փաստաթղթերը (բազան և դրա արխիվները, `data/catalog/`, `data/translations/`, `docs/`)՝ [CC BY 4.0](LICENSE-DATA)։ Հղումը՝ {{TITLE_EN}}, Open Data Armenia, <https://github.com/opendataam/arm-dataset>։
- `data/raw/`-ի սկզբնական ֆայլերը հրապարակել է {{PUBLISHER_HY}}, և դրանք չեն ընդգրկվում այս լիցենզիաներով։ Նախագիծը չի փոխարինում պաշտոնական հրապարակումներին։
