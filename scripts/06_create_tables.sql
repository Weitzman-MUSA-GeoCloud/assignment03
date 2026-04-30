-- Part 6 (stretch challenge): Create BigQuery external tables for merged data
--
-- These tables point to the denormalized files where hourly observations
-- have been pre-joined with site location data during the prepare step.
-- Each observation row already includes latitude, longitude, state, etc.
--
-- Use hive partitioning with the airnow_date partition key.


-- Merged Hourly + Sites — CSV (hive-partitioned)
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_with_sites_csv`
WITH PARTITION COLUMNS
OPTIONS (
    format = 'CSV',
    uris = ['gs://assignment3-jasonfan-data/air_quality/hourly_with_sites/csv/*'],
    hive_partition_uri_prefix = 'gs://assignment3-jasonfan-data/air_quality/hourly_with_sites/csv',
    require_hive_partition_filter = false,
    skip_leading_rows = 1
);


-- Merged Hourly + Sites — JSON-L (hive-partitioned)
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_with_sites_jsonl`
WITH PARTITION COLUMNS
OPTIONS (
    format = 'JSON',
    uris = ['gs://assignment3-jasonfan-data/air_quality/hourly_with_sites/jsonl/*'],
    hive_partition_uri_prefix = 'gs://assignment3-jasonfan-data/air_quality/hourly_with_sites/jsonl',
    require_hive_partition_filter = false
);


-- Merged Hourly + Sites — GeoParquet (hive-partitioned)
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_with_sites_geoparquet`
WITH PARTITION COLUMNS
OPTIONS (
    format = 'PARQUET',
    uris = ['gs://assignment3-jasonfan-data/air_quality/hourly_with_sites/geoparquet/*'],
    hive_partition_uri_prefix = 'gs://assignment3-jasonfan-data/air_quality/hourly_with_sites/geoparquet',
    require_hive_partition_filter = false
);


-- Example: same average-PM2.5-by-state query, no join needed.
-- SELECT StateAbbreviation AS state,
--        AVG(SAFE_CAST(value AS FLOAT64)) AS avg_pm25
-- FROM `air_quality.hourly_with_sites_geoparquet`
-- WHERE airnow_date = '2024-07-15'
--   AND parameter_name = 'PM2.5'
--   AND CountryFIPS = 'US'
-- GROUP BY state
-- ORDER BY avg_pm25 DESC;
