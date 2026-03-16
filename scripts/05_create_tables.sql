-- Part 5: Create BigQuery external tables with hive partitioning
--
-- Re-upload hourly files with hive-partitioned folder structure so that
-- BigQuery can automatically detect the partition key (airnow_date) and
-- only scan relevant files when filtering by date.
--
-- GCS structure:
--   air_quality/hourly/csv/airnow_date=2024-07-01/data.csv
--   air_quality/hourly/jsonl/airnow_date=2024-07-01/data.jsonl
--   air_quality/hourly/parquet/airnow_date=2024-07-01/data.parquet


-- Hourly observations: CSV (hive-partitioned)
CREATE OR REPLACE EXTERNAL TABLE `musageocloud.air_quality.hourly_observations_csv_hive`
WITH PARTITION COLUMNS (airnow_date DATE)
OPTIONS (
  format = 'CSV',
  uris = ['gs://musa5090-s26-yanyang-data/air_quality/hourly/csv/airnow_date=*/data.csv'],
  skip_leading_rows = 1,
  hive_partition_uri_prefix = 'gs://musa5090-s26-yanyang-data/air_quality/hourly/csv'
);

-- Hourly observations: JSON-L (hive-partitioned)
CREATE OR REPLACE EXTERNAL TABLE `musageocloud.air_quality.hourly_observations_jsonl_hive`
WITH PARTITION COLUMNS (airnow_date DATE)
OPTIONS (
  format = 'NEWLINE_DELIMITED_JSON',
  uris = ['gs://musa5090-s26-yanyang-data/air_quality/hourly/jsonl/airnow_date=*/data.jsonl'],
  hive_partition_uri_prefix = 'gs://musa5090-s26-yanyang-data/air_quality/hourly/jsonl'
);

-- Hourly observations: Parquet (hive-partitioned)
CREATE OR REPLACE EXTERNAL TABLE `musageocloud.air_quality.hourly_observations_parquet_hive`
WITH PARTITION COLUMNS (airnow_date DATE)
OPTIONS (
  format = 'PARQUET',
  uris = ['gs://musa5090-s26-yanyang-data/air_quality/hourly/parquet/airnow_date=*/data.parquet'],
  hive_partition_uri_prefix = 'gs://musa5090-s26-yanyang-data/air_quality/hourly/parquet'
);
