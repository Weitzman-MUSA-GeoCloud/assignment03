-- Part 5: Hive-partitioned BigQuery external tables.
-- BigQuery reads airnow_date from airnow_date=YYYY-MM-DD path segments.


-- Hourly observations CSV

CREATE OR REPLACE EXTERNAL TABLE `musa5090-assignment3.air_quality.hourly_observations_csv_hive`
(
  valid_date STRING,
  valid_time STRING,
  aqsid STRING,
  site_name STRING,
  gmt_offset STRING,
  parameter_name STRING,
  reporting_units STRING,
  value STRING,
  data_source STRING
)
WITH PARTITION COLUMNS
(
  airnow_date STRING
)
OPTIONS (
  format = 'CSV',
  uris = ['gs://musa5090-s26-sereinx11-data/air_quality/hourly/csv/*'],
  hive_partition_uri_prefix = 'gs://musa5090-s26-sereinx11-data/air_quality/hourly/csv/',
  skip_leading_rows = 1
);


-- Hourly observations JSONL

CREATE OR REPLACE EXTERNAL TABLE `musa5090-assignment3.air_quality.hourly_observations_jsonl_hive`
(
  valid_date STRING,
  valid_time STRING,
  aqsid STRING,
  site_name STRING,
  gmt_offset STRING,
  parameter_name STRING,
  reporting_units STRING,
  value STRING,
  data_source STRING
)
WITH PARTITION COLUMNS
(
  airnow_date STRING
)
OPTIONS (
  format = 'NEWLINE_DELIMITED_JSON',
  uris = ['gs://musa5090-s26-sereinx11-data/air_quality/hourly/jsonl/*'],
  hive_partition_uri_prefix = 'gs://musa5090-s26-sereinx11-data/air_quality/hourly/jsonl/'
);


-- Hourly observations Parquet

CREATE OR REPLACE EXTERNAL TABLE `musa5090-assignment3.air_quality.hourly_observations_parquet_hive`
WITH PARTITION COLUMNS
(
  airnow_date STRING
)
OPTIONS (
  format = 'PARQUET',
  uris = ['gs://musa5090-s26-sereinx11-data/air_quality/hourly/parquet/*'],
  hive_partition_uri_prefix = 'gs://musa5090-s26-sereinx11-data/air_quality/hourly/parquet/'
);


-- Verification: one partition

SELECT
  'hourly_observations_csv_hive' AS table_name,
  COUNT(*) AS row_count
FROM `musa5090-assignment3.air_quality.hourly_observations_csv_hive`
WHERE airnow_date = '2024-07-15'
UNION ALL
SELECT
  'hourly_observations_jsonl_hive' AS table_name,
  COUNT(*) AS row_count
FROM `musa5090-assignment3.air_quality.hourly_observations_jsonl_hive`
WHERE airnow_date = '2024-07-15'
UNION ALL
SELECT
  'hourly_observations_parquet_hive' AS table_name,
  COUNT(*) AS row_count
FROM `musa5090-assignment3.air_quality.hourly_observations_parquet_hive`
WHERE airnow_date = '2024-07-15';


-- Verification: all rows

SELECT
  'hourly_observations_csv_hive' AS table_name,
  COUNT(*) AS row_count
FROM `musa5090-assignment3.air_quality.hourly_observations_csv_hive`
UNION ALL
SELECT
  'hourly_observations_jsonl_hive' AS table_name,
  COUNT(*) AS row_count
FROM `musa5090-assignment3.air_quality.hourly_observations_jsonl_hive`
UNION ALL
SELECT
  'hourly_observations_parquet_hive' AS table_name,
  COUNT(*) AS row_count
FROM `musa5090-assignment3.air_quality.hourly_observations_parquet_hive`;


-- Sample partition-pruned query

SELECT
  airnow_date,
  site_name,
  parameter_name,
  reporting_units,
  COUNT(*) AS observation_count,
  AVG(SAFE_CAST(value AS FLOAT64)) AS average_value
FROM `musa5090-assignment3.air_quality.hourly_observations_parquet_hive`
WHERE airnow_date = '2024-07-15'
  AND parameter_name = 'PM2.5'
GROUP BY airnow_date, site_name, parameter_name, reporting_units
ORDER BY average_value DESC
LIMIT 25;
