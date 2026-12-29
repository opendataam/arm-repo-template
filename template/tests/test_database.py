"""Checks of the built database; skipped until `make build`."""

# TODO(template): add test_known_values with 5-10 values read by eye from the source files (first and last period, a dash, each layout).


def test_no_failed_checks(database):
    assert database.execute("SELECT check_name, details FROM qc_summary WHERE status = 'ERROR'").fetchall() == []


def test_everything_is_documented(database):
    assert database.execute("SELECT table_name FROM duckdb_tables() WHERE comment IS NULL").fetchall() == []
    assert database.execute("SELECT view_name FROM duckdb_views() WHERE NOT internal AND comment IS NULL").fetchall() == []
    assert database.execute("""SELECT table_name, column_name FROM duckdb_columns() JOIN duckdb_tables() USING (table_name)
        WHERE duckdb_columns.comment IS NULL""").fetchall() == []


def test_names_exist_in_three_languages(database):
    missing = database.execute("""SELECT label_source FROM dim_indicator
        WHERE label_hy IS NULL OR label_en IS NULL OR label_ru IS NULL""").fetchall()
    assert missing == []


def test_latest_view_has_one_value_per_key(database):
    assert database.execute("""SELECT count(*) FROM (SELECT 1 FROM v_observation_latest
        GROUP BY indicator_id, territory_code, period_type, period_start, period_end, unit_code HAVING count(*) > 1)""").fetchone() == (0,)
