-- Views. Names start with v_, every view has a comment.

CREATE VIEW v_sources AS
SELECT l.document_id, l.file_id, l.edition_no, l.is_latest, d.is_listed, d.lang, d.url, d.original_filename,
       d.title_source, d.title_hy, d.title_en, d.title_ru, f.ext, f.size_bytes, f.sha256, f.downloaded_at, f.local_path,
       (SELECT count(*) FROM meta_sheet s WHERE s.file_id = l.file_id) AS n_sheets,
       (SELECT count(*) FROM observation o WHERE o.file_id = l.file_id) AS n_observations
FROM meta_document_file l JOIN meta_document d USING (document_id) JOIN meta_file f USING (file_id);
COMMENT ON VIEW v_sources IS 'Inventory of the sources: every edition of every document with its address, size and checksum.';

CREATE VIEW v_observation AS
WITH source AS (
    -- A file linked from several pages or languages counts once.
    SELECT file_id, arg_min(url, document_id) AS source_url, bool_or(is_latest) AS is_latest_edition,
           max(downloaded_at) AS downloaded_at
    FROM v_sources GROUP BY file_id
)
SELECT o.indicator_id, i.label_hy AS indicator_hy, i.label_en AS indicator_en, i.label_ru AS indicator_ru,
       o.territory_code, o.period_type, o.period_start, o.period_end, year(o.period_end) AS period_year,
       o.value, o.status, o.unit_code, u.name_hy AS unit_hy, u.name_en AS unit_en, u.name_ru AS unit_ru,
       o.value * u.multiplier AS value_base, u.base_unit,
       s.title_hy AS table_hy, s.title_en AS table_en, s.title_ru AS table_ru,
       r.is_latest_edition, r.downloaded_at, r.source_url, o.file_id, o.sheet_index, s.sheet_name, o.row_num, o.col_num
FROM observation o
JOIN dim_indicator i USING (indicator_id)
JOIN dim_unit u USING (unit_code)
JOIN meta_sheet s USING (file_id, sheet_index)
JOIN source r USING (file_id);
COMMENT ON VIEW v_observation IS 'All published values with names in three languages and the source cell. Repeated publications are included: use v_observation_latest for time series.';

-- TODO(template): order by the reference period of the publication when the source has one.
CREATE VIEW v_observation_latest AS
SELECT * FROM v_observation
WHERE is_latest_edition
QUALIFY row_number() OVER (
    PARTITION BY indicator_id, territory_code, period_type, period_start, period_end, unit_code
    ORDER BY downloaded_at DESC, file_id, sheet_index DESC, row_num DESC, col_num DESC) = 1;
COMMENT ON VIEW v_observation_latest IS 'One current value per indicator, territory, period and unit: the starting point for analysis.';

CREATE VIEW v_translation_required AS
SELECT label_source AS source_text FROM dim_indicator
UNION SELECT title_source FROM meta_sheet WHERE title_source IS NOT NULL
UNION SELECT title_source FROM meta_document WHERE title_source IS NOT NULL
UNION SELECT coalesce(title_hy, title_en, title_ru) FROM meta_page WHERE coalesce(title_hy, title_en, title_ru) IS NOT NULL;
COMMENT ON VIEW v_translation_required IS 'Published texts that must exist in three languages.';
