-- Part 5: Create BigQuery external tables with hive partitioning
--
-- Create new external tables that use the hive-partitioned folder
-- structure from 05_upload_to_gcs. BigQuery can automatically detect
-- the partition key (airnow_date) from folder names like:
--     airnow_date=2024-07-01/data.csv
--
-- This allows BigQuery to prune partitions when filtering by date,
-- so queries like WHERE airnow_date = '2024-07-15' only scan one
-- day's file instead of all 31.


-- Hourly Observations — CSV (hive-partitioned)
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_csv_hive` (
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
WITH PARTITION COLUMNS
OPTIONS (
    format = 'CSV',
    uris = ['gs://assignment3-jasonfan-data/air_quality/hourly/csv/*'],
    hive_partition_uri_prefix = 'gs://assignment3-jasonfan-data/air_quality/hourly/csv',
    require_hive_partition_filter = false,
    skip_leading_rows = 1
);


-- Hourly Observations — JSON-L (hive-partitioned)
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_jsonl_hive` (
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
WITH PARTITION COLUMNS
OPTIONS (
    format = 'JSON',
    uris = ['gs://assignment3-jasonfan-data/air_quality/hourly/jsonl/*'],
    hive_partition_uri_prefix = 'gs://assignment3-jasonfan-data/air_quality/hourly/jsonl',
    require_hive_partition_filter = false
);


-- Hourly Observations — Parquet (hive-partitioned)
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_parquet_hive`
WITH PARTITION COLUMNS
OPTIONS (
    format = 'PARQUET',
    uris = ['gs://assignment3-jasonfan-data/air_quality/hourly/parquet/*'],
    hive_partition_uri_prefix = 'gs://assignment3-jasonfan-data/air_quality/hourly/parquet',
    require_hive_partition_filter = false
);


-- Example pruned query: only scans the file for 2024-07-15
-- SELECT COUNT(*)
-- FROM `air_quality.hourly_observations_parquet_hive`
-- WHERE airnow_date = '2024-07-15';
