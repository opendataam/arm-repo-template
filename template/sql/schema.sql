-- Tables. Every table and every column has a comment: docs/data_dictionary.md is generated from them.
-- No semicolons inside SQL comments or COMMENT texts of this file: it is executed as one script.

CREATE TABLE meta_language (
    lang VARCHAR PRIMARY KEY,
    name_en VARCHAR NOT NULL,
    name_native VARCHAR NOT NULL
);
COMMENT ON TABLE meta_language IS 'Languages of the database.';
COMMENT ON COLUMN meta_language.lang IS 'ISO 639-1 code: hy, en or ru.';
COMMENT ON COLUMN meta_language.name_en IS 'English name of the language.';
COMMENT ON COLUMN meta_language.name_native IS 'Name of the language in the language itself.';

CREATE TABLE meta_page (
    page_id VARCHAR PRIMARY KEY,
    lang VARCHAR NOT NULL,
    url VARCHAR NOT NULL,
    title_hy VARCHAR,
    title_en VARCHAR,
    title_ru VARCHAR,
    fetched_at TIMESTAMPTZ NOT NULL,
    sha256 VARCHAR NOT NULL,
    local_path VARCHAR NOT NULL
);
COMMENT ON TABLE meta_page IS 'Pages of the source site from which the documents were collected.';
COMMENT ON COLUMN meta_page.page_id IS 'Identifier given by this project (config.PAGES).';
COMMENT ON COLUMN meta_page.lang IS 'Language version of the site.';
COMMENT ON COLUMN meta_page.url IS 'Address of the page.';
COMMENT ON COLUMN meta_page.title_hy IS 'Title in Armenian.';
COMMENT ON COLUMN meta_page.title_en IS 'Title in English.';
COMMENT ON COLUMN meta_page.title_ru IS 'Title in Russian.';
COMMENT ON COLUMN meta_page.fetched_at IS 'Time of the last download.';
COMMENT ON COLUMN meta_page.sha256 IS 'SHA-256 of the archived HTML.';
COMMENT ON COLUMN meta_page.local_path IS 'Archived copy, relative to the repository root.';

CREATE TABLE meta_document (
    document_id VARCHAR PRIMARY KEY,
    page_id VARCHAR NOT NULL,
    lang VARCHAR NOT NULL,
    url VARCHAR NOT NULL,
    original_filename VARCHAR NOT NULL,
    title_source VARCHAR,
    title_hy VARCHAR,
    title_en VARCHAR,
    title_ru VARCHAR,
    is_listed BOOLEAN NOT NULL,
    first_seen_at TIMESTAMPTZ NOT NULL,
    last_seen_at TIMESTAMPTZ NOT NULL
);
COMMENT ON TABLE meta_document IS 'Document links of the source pages. One row is one address.';
COMMENT ON COLUMN meta_document.document_id IS 'Stable identifier derived from the address.';
COMMENT ON COLUMN meta_document.page_id IS 'First page that links to the document.';
COMMENT ON COLUMN meta_document.lang IS 'Language version of that page, not necessarily the language of the document.';
COMMENT ON COLUMN meta_document.url IS 'Address of the document.';
COMMENT ON COLUMN meta_document.original_filename IS 'File name in the address.';
COMMENT ON COLUMN meta_document.title_source IS 'Link text as published.';
COMMENT ON COLUMN meta_document.title_hy IS 'Title in Armenian.';
COMMENT ON COLUMN meta_document.title_en IS 'Title in English.';
COMMENT ON COLUMN meta_document.title_ru IS 'Title in Russian.';
COMMENT ON COLUMN meta_document.is_listed IS 'FALSE when the document has disappeared from the site and only the archived copy remains.';
COMMENT ON COLUMN meta_document.first_seen_at IS 'First collection that found the document.';
COMMENT ON COLUMN meta_document.last_seen_at IS 'Last collection that found the document.';

CREATE TABLE meta_file (
    file_id VARCHAR PRIMARY KEY,
    sha256 VARCHAR NOT NULL UNIQUE,
    ext VARCHAR NOT NULL,
    size_bytes BIGINT NOT NULL,
    downloaded_at TIMESTAMPTZ NOT NULL,
    local_path VARCHAR NOT NULL
);
COMMENT ON TABLE meta_file IS 'Distinct downloaded files. One row is one content.';
COMMENT ON COLUMN meta_file.file_id IS 'First 16 characters of the SHA-256.';
COMMENT ON COLUMN meta_file.sha256 IS 'SHA-256 of the file, checked before every build.';
COMMENT ON COLUMN meta_file.ext IS 'File format.';
COMMENT ON COLUMN meta_file.size_bytes IS 'Size in bytes.';
COMMENT ON COLUMN meta_file.downloaded_at IS 'Time of the first download of this content.';
COMMENT ON COLUMN meta_file.local_path IS 'Archived copy, relative to the repository root.';

CREATE TABLE meta_document_file (
    document_id VARCHAR NOT NULL,
    file_id VARCHAR NOT NULL,
    edition_no INTEGER NOT NULL,
    is_latest BOOLEAN NOT NULL,
    PRIMARY KEY (document_id, file_id)
);
COMMENT ON TABLE meta_document_file IS 'Editions: the files found under the address of a document over time.';
COMMENT ON COLUMN meta_document_file.document_id IS 'Document.';
COMMENT ON COLUMN meta_document_file.file_id IS 'File.';
COMMENT ON COLUMN meta_document_file.edition_no IS 'Number of the edition, 1 for the first collected one.';
COMMENT ON COLUMN meta_document_file.is_latest IS 'TRUE for the edition currently published.';

CREATE TABLE meta_sheet (
    file_id VARCHAR NOT NULL,
    sheet_index INTEGER NOT NULL,
    sheet_name VARCHAR NOT NULL,
    is_hidden BOOLEAN NOT NULL,
    n_cells INTEGER NOT NULL,
    parser VARCHAR NOT NULL,
    title_source VARCHAR,
    title_hy VARCHAR,
    title_en VARCHAR,
    title_ru VARCHAR,
    PRIMARY KEY (file_id, sheet_index)
);
COMMENT ON TABLE meta_sheet IS 'Sheets of the workbooks and how each one was read.';
COMMENT ON COLUMN meta_sheet.file_id IS 'File.';
COMMENT ON COLUMN meta_sheet.sheet_index IS 'Position of the sheet, from 1.';
COMMENT ON COLUMN meta_sheet.sheet_name IS 'Name of the sheet as published.';
COMMENT ON COLUMN meta_sheet.is_hidden IS 'TRUE when the publisher has hidden the sheet.';
COMMENT ON COLUMN meta_sheet.n_cells IS 'Number of non-empty cells.';
COMMENT ON COLUMN meta_sheet.parser IS 'Module of the parsers package that read the sheet, or empty.';
COMMENT ON COLUMN meta_sheet.title_source IS 'Title printed on the sheet.';
COMMENT ON COLUMN meta_sheet.title_hy IS 'Title in Armenian.';
COMMENT ON COLUMN meta_sheet.title_en IS 'Title in English.';
COMMENT ON COLUMN meta_sheet.title_ru IS 'Title in Russian.';

CREATE TABLE raw_cell (
    file_id VARCHAR NOT NULL,
    sheet_index INTEGER NOT NULL,
    row_num INTEGER NOT NULL,
    col_num INTEGER NOT NULL,
    value_text VARCHAR,
    value_number DOUBLE,
    PRIMARY KEY (file_id, sheet_index, row_num, col_num)
);
COMMENT ON TABLE raw_cell IS 'Every non-empty source cell as published, without interpretation. Only e-mail addresses are removed.';
COMMENT ON COLUMN raw_cell.file_id IS 'File.';
COMMENT ON COLUMN raw_cell.sheet_index IS 'Position of the sheet, from 1.';
COMMENT ON COLUMN raw_cell.row_num IS 'Row, from 1.';
COMMENT ON COLUMN raw_cell.col_num IS 'Column, from 1.';
COMMENT ON COLUMN raw_cell.value_text IS 'Text, date or logical value.';
COMMENT ON COLUMN raw_cell.value_number IS 'Value of a numeric cell.';

CREATE TABLE ignored_cell (
    file_id VARCHAR NOT NULL,
    sheet_index INTEGER NOT NULL,
    row_num INTEGER NOT NULL,
    col_num INTEGER NOT NULL,
    reason VARCHAR NOT NULL,
    PRIMARY KEY (file_id, sheet_index, row_num, col_num)
);
COMMENT ON TABLE ignored_cell IS 'Source cells with a number that a parser deliberately did not turn into observations.';
COMMENT ON COLUMN ignored_cell.file_id IS 'File.';
COMMENT ON COLUMN ignored_cell.sheet_index IS 'Position of the sheet, from 1.';
COMMENT ON COLUMN ignored_cell.row_num IS 'Row, from 1.';
COMMENT ON COLUMN ignored_cell.col_num IS 'Column, from 1.';
COMMENT ON COLUMN ignored_cell.reason IS 'Why the number is not an observation, for example a period header.';

CREATE TABLE dim_unit (
    unit_code VARCHAR PRIMARY KEY,
    name_hy VARCHAR NOT NULL,
    name_en VARCHAR NOT NULL,
    name_ru VARCHAR NOT NULL,
    base_unit VARCHAR NOT NULL,
    multiplier DOUBLE NOT NULL
);
COMMENT ON TABLE dim_unit IS 'Units of measure.';
COMMENT ON COLUMN dim_unit.unit_code IS 'Code of the unit.';
COMMENT ON COLUMN dim_unit.name_hy IS 'Name in Armenian.';
COMMENT ON COLUMN dim_unit.name_en IS 'Name in English.';
COMMENT ON COLUMN dim_unit.name_ru IS 'Name in Russian.';
COMMENT ON COLUMN dim_unit.base_unit IS 'Unit after multiplication, for example AMD for AMD_MN.';
COMMENT ON COLUMN dim_unit.multiplier IS 'Factor from the published unit to the base unit.';

CREATE TABLE dim_indicator (
    indicator_id VARCHAR PRIMARY KEY,
    source_lang VARCHAR NOT NULL,
    label_source VARCHAR NOT NULL,
    label_hy VARCHAR,
    label_en VARCHAR,
    label_ru VARCHAR
);
COMMENT ON TABLE dim_indicator IS 'Indicators with names in three languages.';
COMMENT ON COLUMN dim_indicator.indicator_id IS 'Stable identifier derived from the published name.';
COMMENT ON COLUMN dim_indicator.source_lang IS 'Language of the published name.';
COMMENT ON COLUMN dim_indicator.label_source IS 'Name as published.';
COMMENT ON COLUMN dim_indicator.label_hy IS 'Name in Armenian.';
COMMENT ON COLUMN dim_indicator.label_en IS 'Name in English.';
COMMENT ON COLUMN dim_indicator.label_ru IS 'Name in Russian.';

CREATE TABLE observation (
    file_id VARCHAR NOT NULL,
    sheet_index INTEGER NOT NULL,
    row_num INTEGER NOT NULL,
    col_num INTEGER NOT NULL,
    indicator_id VARCHAR NOT NULL,
    territory_code VARCHAR,
    period_type VARCHAR NOT NULL,
    period_start DATE NOT NULL,
    period_end DATE NOT NULL,
    unit_code VARCHAR NOT NULL,
    value DOUBLE,
    status VARCHAR NOT NULL,
    value_text VARCHAR,
    PRIMARY KEY (file_id, sheet_index, row_num, col_num)
);
COMMENT ON TABLE observation IS 'Published values in long format. One row is one source cell, repeated publications included.';
COMMENT ON COLUMN observation.file_id IS 'File.';
COMMENT ON COLUMN observation.sheet_index IS 'Position of the sheet, from 1.';
COMMENT ON COLUMN observation.row_num IS 'Row of the source cell.';
COMMENT ON COLUMN observation.col_num IS 'Column of the source cell.';
COMMENT ON COLUMN observation.indicator_id IS 'Indicator.';
COMMENT ON COLUMN observation.territory_code IS 'Code of arm-territories (AM-ER, AM-LO.community.alaverdi), NULL when the value is for the whole country.';
COMMENT ON COLUMN observation.period_type IS 'month, quarter, ytd (cumulative from January), year or date (state on period_end).';
COMMENT ON COLUMN observation.period_start IS 'First day of the period.';
COMMENT ON COLUMN observation.period_end IS 'Last day of the period.';
COMMENT ON COLUMN observation.unit_code IS 'Unit as published.';
COMMENT ON COLUMN observation.value IS 'Value as published, not scaled, NULL when status is not value.';
COMMENT ON COLUMN observation.status IS 'value, dash, not_available or not_applicable.';
COMMENT ON COLUMN observation.value_text IS 'Cell content as printed.';

CREATE TABLE translation (
    source_text VARCHAR PRIMARY KEY,
    source_lang VARCHAR NOT NULL,
    hy VARCHAR,
    en VARCHAR,
    ru VARCHAR,
    method VARCHAR,
    reviewed BOOLEAN NOT NULL
);
COMMENT ON TABLE translation IS 'Translation memory used by the dimensions and titles.';
COMMENT ON COLUMN translation.source_text IS 'Text as published.';
COMMENT ON COLUMN translation.source_lang IS 'Language of the published text.';
COMMENT ON COLUMN translation.hy IS 'Armenian text.';
COMMENT ON COLUMN translation.en IS 'English text.';
COMMENT ON COLUMN translation.ru IS 'Russian text.';
COMMENT ON COLUMN translation.method IS 'Where the translation comes from: official, a model name, assistant or manual.';
COMMENT ON COLUMN translation.reviewed IS 'TRUE only when a person has checked the translation.';

CREATE TABLE qc_summary (
    check_name VARCHAR PRIMARY KEY,
    status VARCHAR NOT NULL,
    details VARCHAR NOT NULL
);
COMMENT ON TABLE qc_summary IS 'Results of the quality checks of the build.';
COMMENT ON COLUMN qc_summary.check_name IS 'Name of the check.';
COMMENT ON COLUMN qc_summary.status IS 'OK, WARN (a property of the source) or ERROR (stops the build).';
COMMENT ON COLUMN qc_summary.details IS 'Number of cases and an explanation.';
