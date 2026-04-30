-- Part 4: Create BigQuery external tables
--
-- Create these tables in a dataset named `air_quality`.
-- Use wildcard URIs for the hourly data tables so a single table
-- spans all 31 days of files.
--
-- After creating the tables, verify they work by running:
--     SELECT count(*) FROM air_quality.<table_name>;

-- Replace <BUCKET> with your bucket, e.g. assignment3-jasonfan-data


-- Hourly Observations — CSV
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_csv` (
    valid_date STRING,
    valid_time STRING,
    aqsid STRING,
    site_name STRING,
    gmt_offset FLOAT64,
    parameter_name STRING,
    reporting_units STRING,
    value FLOAT64,
    data_source STRING
)
OPTIONS (
    format = 'CSV',
    uris = ['gs://assignment3-jasonfan-data/air_quality/hourly/2024-*.csv'],
    skip_leading_rows = 1
);


-- Hourly Observations — JSON-L
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_jsonl` (
    valid_date STRING,
    valid_time STRING,
    aqsid STRING,
    site_name STRING,
    gmt_offset FLOAT64,
    parameter_name STRING,
    reporting_units STRING,
    value FLOAT64,
    data_source STRING
)
OPTIONS (
    format = 'JSON',
    uris = ['gs://assignment3-jasonfan-data/air_quality/hourly/2024-*.jsonl']
);


-- Hourly Observations — Parquet
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_parquet`
OPTIONS (
    format = 'PARQUET',
    uris = ['gs://assignment3-jasonfan-data/air_quality/hourly/2024-*.parquet']
);


-- Site Locations — CSV
CREATE OR REPLACE EXTERNAL TABLE `air_quality.site_locations_csv`
OPTIONS (
    format = 'CSV',
    uris = ['gs://assignment3-jasonfan-data/air_quality/sites/site_locations.csv'],
    skip_leading_rows = 1
);


-- Site Locations — JSON-L
CREATE OR REPLACE EXTERNAL TABLE `air_quality.site_locations_jsonl`
OPTIONS (
    format = 'JSON',
    uris = ['gs://assignment3-jasonfan-data/air_quality/sites/site_locations.jsonl']
);


-- Site Locations — GeoParquet
CREATE OR REPLACE EXTERNAL TABLE `air_quality.site_locations_geoparquet`
OPTIONS (
    format = 'PARQUET',
    uris = ['gs://assignment3-jasonfan-data/air_quality/sites/site_locations.geoparquet']
);


-- Verification: row counts should match across formats
-- SELECT 'csv' AS fmt, COUNT(*) AS n FROM `air_quality.hourly_observations_csv`
-- UNION ALL SELECT 'jsonl', COUNT(*) FROM `air_quality.hourly_observations_jsonl`
-- UNION ALL SELECT 'parquet', COUNT(*) FROM `air_quality.hourly_observations_parquet`;


-- Cross-table join query: average PM2.5 by state for 2024-07-15
SELECT
    s.StateAbbreviation AS state,
    AVG(SAFE_CAST(h.value AS FLOAT64)) AS avg_pm25,
    COUNT(*) AS n_observations
FROM `air_quality.hourly_observations_parquet` AS h
JOIN `air_quality.site_locations_csv` AS s
    ON h.aqsid = s.AQSID
WHERE h.parameter_name = 'PM2.5'
    AND h.valid_date = '07/15/24'
    AND s.CountryFIPS = 'US'
    AND h.value IS NOT NULL
GROUP BY state
ORDER BY avg_pm25 DESC;
