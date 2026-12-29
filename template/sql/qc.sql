-- Quality checks. ERROR: the build is wrong and must not be published. WARN: a property of the source to be described
-- in docs/*/data_quality.md. Never turn an ERROR into a WARN to make the build pass.

INSERT INTO qc_summary
SELECT 'source_files', if(count(*) > 0, 'OK', 'ERROR'), count(*) || ' files, ' || coalesce(sum(size_bytes), 0) || ' bytes' FROM meta_file;

INSERT INTO qc_summary
SELECT 'documents_downloaded', if(count(*) = 0, 'OK', 'ERROR'), count(*) || ' documents without a downloaded file'
FROM meta_document d ANTI JOIN meta_document_file l USING (document_id);

INSERT INTO qc_summary
SELECT 'documents_removed', if(count(*) = 0, 'OK', 'WARN'), count(*) || ' documents no longer on the site, kept from the archive'
FROM meta_document WHERE NOT is_listed;

INSERT INTO qc_summary
SELECT 'observations', if(count(*) > 0, 'OK', 'ERROR'),
       count(*) || ' observations, ' || count(*) FILTER (WHERE status <> 'value') || ' of them without a value' FROM observation;

INSERT INTO qc_summary
SELECT 'numeric_cells_accounted', if(count(*) = 0, 'OK', 'ERROR'), count(*) || ' numeric source cells neither parsed nor ignored with a reason'
FROM raw_cell c
ANTI JOIN observation o USING (file_id, sheet_index, row_num, col_num)
ANTI JOIN ignored_cell g USING (file_id, sheet_index, row_num, col_num)
WHERE c.value_number IS NOT NULL OR regexp_full_match(c.value_text, '[-−]?[0-9][0-9 ]*([.,][0-9]+)?');

INSERT INTO qc_summary
SELECT 'values_match_source', if(count(*) = 0, 'OK', 'ERROR'), count(*) || ' observations that differ from the numeric source cell'
FROM observation o JOIN raw_cell c USING (file_id, sheet_index, row_num, col_num)
WHERE c.value_number IS NOT NULL AND o.value IS DISTINCT FROM c.value_number;

INSERT INTO qc_summary
SELECT 'status_and_value', if(count(*) = 0, 'OK', 'ERROR'), count(*) || ' observations whose status contradicts the value'
FROM observation
WHERE status NOT IN ('value', 'dash', 'not_available', 'not_applicable') OR (status = 'value') <> (value IS NOT NULL);

INSERT INTO qc_summary
SELECT 'periods', if(count(*) = 0, 'OK', 'ERROR'), count(*) || ' observations with an impossible period'
FROM observation
WHERE period_start > period_end OR period_end > current_date + INTERVAL 5 YEAR
   OR period_type NOT IN ('month', 'quarter', 'ytd', 'year', 'date');

INSERT INTO qc_summary
SELECT 'references', if(count(*) = 0, 'OK', 'ERROR'), count(*) || ' observations without an indicator or a unit'
FROM observation o LEFT JOIN dim_indicator i USING (indicator_id) LEFT JOIN dim_unit u USING (unit_code)
WHERE i.indicator_id IS NULL OR u.unit_code IS NULL;

INSERT INTO qc_summary
SELECT 'repeated_keys', if(count(*) = 0, 'OK', 'WARN'), count(*) || ' indicator periods with several values in one sheet'
FROM (SELECT 1 FROM observation
      GROUP BY file_id, sheet_index, indicator_id, territory_code, period_type, period_start, period_end, unit_code HAVING count(*) > 1);

INSERT INTO qc_summary
SELECT 'revised_values', if(count(*) = 0, 'OK', 'WARN'), count(*) || ' indicator periods published with different values'
FROM (SELECT 1 FROM observation WHERE value IS NOT NULL
      GROUP BY indicator_id, territory_code, period_type, period_start, period_end, unit_code HAVING count(DISTINCT value) > 1);

INSERT INTO qc_summary
SELECT 'hidden_sheets', if(count(*) = 0, 'OK', 'WARN'), count(*) || ' sheets hidden by the publisher' FROM meta_sheet WHERE is_hidden;

INSERT INTO qc_summary
SELECT 'translation_coverage', if(count(*) = 0, 'OK', 'WARN'), count(*) || ' names without all three languages'
FROM (SELECT label_hy AS hy, label_en AS en, label_ru AS ru FROM dim_indicator
      UNION ALL SELECT title_hy, title_en, title_ru FROM meta_sheet WHERE title_source IS NOT NULL
      UNION ALL SELECT title_hy, title_en, title_ru FROM meta_document WHERE title_source IS NOT NULL
      UNION ALL SELECT title_hy, title_en, title_ru FROM meta_page)
WHERE hy IS NULL OR en IS NULL OR ru IS NULL;

INSERT INTO qc_summary
SELECT 'personal_data', if(count(*) = 0, 'OK', 'ERROR'), count(*) || ' source cells with an e-mail address'
FROM raw_cell WHERE regexp_matches(value_text, '[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z]{2,}');
