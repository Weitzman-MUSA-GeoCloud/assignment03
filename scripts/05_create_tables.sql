-- Part 5: Create BigQuery external tables with hive partitioning
--
-- These tables read from the hive-partitioned layout produced by
-- scripts/05_upload_to_gcs.py:
--     gs://<bucket>/air_quality/hourly/<format>/airnow_date=<date>/data.<ext>
--
-- The hive_partition_uri_prefix tells BigQuery where the partition
-- keys begin in the path. Queries with WHERE airnow_date = '...'
-- will then only scan that single partition's file instead of all 31.


-- ---------------------------------------------------------------
-- Hourly Observations — CSV (hive-partitioned)
-- ---------------------------------------------------------------
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_csv_hive`
WITH PARTITION COLUMNS (airnow_date DATE)
OPTIONS (
  format = 'CSV',
  uris = ['gs://musa5090-s26-zhanchaoyang-data/air_quality/hourly/csv/*'],
  hive_partition_uri_prefix = 'gs://musa5090-s26-zhanchaoyang-data/air_quality/hourly/csv',
  require_hive_partition_filter = false,
  skip_leading_rows = 1
);


-- ---------------------------------------------------------------
-- Hourly Observations — JSON-L (hive-partitioned)
-- ---------------------------------------------------------------
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_jsonl_hive`
WITH PARTITION COLUMNS (airnow_date DATE)
OPTIONS (
  format = 'JSON',
  uris = ['gs://musa5090-s26-zhanchaoyang-data/air_quality/hourly/jsonl/*'],
  hive_partition_uri_prefix = 'gs://musa5090-s26-zhanchaoyang-data/air_quality/hourly/jsonl',
  require_hive_partition_filter = false
);


-- ---------------------------------------------------------------
-- Hourly Observations — Parquet (hive-partitioned)
-- ---------------------------------------------------------------
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_parquet_hive`
WITH PARTITION COLUMNS (airnow_date DATE)
OPTIONS (
  format = 'PARQUET',
  uris = ['gs://musa5090-s26-zhanchaoyang-data/air_quality/hourly/parquet/*'],
  hive_partition_uri_prefix = 'gs://musa5090-s26-zhanchaoyang-data/air_quality/hourly/parquet',
  require_hive_partition_filter = false
);


-- ---------------------------------------------------------------
-- Sanity check: this query should only scan a single day's file
-- (look at "Bytes processed" in the BigQuery job details).
-- ---------------------------------------------------------------
SELECT COUNT(*)
FROM `air_quality.hourly_observations_parquet_hive`
WHERE airnow_date = DATE '2024-07-15';
