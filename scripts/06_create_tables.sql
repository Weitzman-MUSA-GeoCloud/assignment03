-- Part 6 (stretch challenge): Create BigQuery external tables for merged data
--
-- These tables point to the denormalized files where hourly observations
-- have been pre-joined with site location data during the prepare step.
-- Each observation row already includes latitude, longitude, state, etc.
--
-- Hive-partitioned by airnow_date so queries that filter by date only
-- scan a single partition.


-- ---------------------------------------------------------------
-- Merged Hourly + Sites — CSV (hive-partitioned)
-- ---------------------------------------------------------------
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_with_sites_csv`
WITH PARTITION COLUMNS (airnow_date DATE)
OPTIONS (
  format = 'CSV',
  uris = ['gs://musa5090-s26-zhanchaoyang-data/air_quality/hourly_with_sites/csv/*'],
  hive_partition_uri_prefix = 'gs://musa5090-s26-zhanchaoyang-data/air_quality/hourly_with_sites/csv',
  require_hive_partition_filter = false,
  skip_leading_rows = 1
);


-- ---------------------------------------------------------------
-- Merged Hourly + Sites — JSON-L (hive-partitioned)
-- ---------------------------------------------------------------
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_with_sites_jsonl`
WITH PARTITION COLUMNS (airnow_date DATE)
OPTIONS (
  format = 'JSON',
  uris = ['gs://musa5090-s26-zhanchaoyang-data/air_quality/hourly_with_sites/jsonl/*'],
  hive_partition_uri_prefix = 'gs://musa5090-s26-zhanchaoyang-data/air_quality/hourly_with_sites/jsonl',
  require_hive_partition_filter = false
);


-- ---------------------------------------------------------------
-- Merged Hourly + Sites — GeoParquet (hive-partitioned)
-- ---------------------------------------------------------------
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_with_sites_geoparquet`
WITH PARTITION COLUMNS (airnow_date DATE)
OPTIONS (
  format = 'PARQUET',
  uris = ['gs://musa5090-s26-zhanchaoyang-data/air_quality/hourly_with_sites/geoparquet/*'],
  hive_partition_uri_prefix = 'gs://musa5090-s26-zhanchaoyang-data/air_quality/hourly_with_sites/geoparquet',
  require_hive_partition_filter = false
);


-- ---------------------------------------------------------------
-- Now this is a single-table query — no JOIN needed.
-- ---------------------------------------------------------------
SELECT
  StateAbbreviation AS state,
  COUNT(*) AS observation_count,
  AVG(SAFE_CAST(value AS FLOAT64)) AS avg_pm25
FROM `air_quality.hourly_with_sites_geoparquet`
WHERE airnow_date  = DATE '2024-07-15'
  AND parameter_name = 'PM2.5'
  AND CountryFIPS    = 'US'
GROUP BY state
ORDER BY avg_pm25 DESC;
