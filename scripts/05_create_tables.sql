-- Part 5: Create BigQuery external tables with hive partitioning
--
-- BigQuery detects airnow_date automatically from folder names like:
--     airnow_date=2024-07-01/data.csv
-- Queries with WHERE airnow_date = '2024-07-15' only scan one file.

-- Hourly Observations — CSV (hive-partitioned)
CREATE OR REPLACE EXTERNAL TABLE `project-90eada03-7af6-49f6-ada.air_quality.hourly_observations_csv_hive`
(
    valid_date      STRING,
    valid_time      STRING,
    aqsid           STRING,
    site_name       STRING,
    gmt_offset      FLOAT64,
    parameter_name  STRING,
    reporting_units STRING,
    value           FLOAT64,
    data_source     STRING
)
WITH PARTITION COLUMNS (
    airnow_date DATE
)
OPTIONS (
    format = 'CSV',
    skip_leading_rows = 1,
    uris = ['gs://musa5090-s26-mayaano-data/air_quality/hourly/csv/*'],
    hive_partition_uri_prefix = 'gs://musa5090-s26-mayaano-data/air_quality/hourly/csv'
);

-- Hourly Observations — JSON-L (hive-partitioned)
CREATE OR REPLACE EXTERNAL TABLE `project-90eada03-7af6-49f6-ada.air_quality.hourly_observations_jsonl_hive`
(
    valid_date      STRING,
    valid_time      STRING,
    aqsid           STRING,
    site_name       STRING,
    gmt_offset      FLOAT64,
    parameter_name  STRING,
    reporting_units STRING,
    value           FLOAT64,
    data_source     STRING
)
WITH PARTITION COLUMNS (
    airnow_date DATE
)
OPTIONS (
    format = 'NEWLINE_DELIMITED_JSON',
    uris = ['gs://musa5090-s26-mayaano-data/air_quality/hourly/jsonl/*'],
    hive_partition_uri_prefix = 'gs://musa5090-s26-mayaano-data/air_quality/hourly/jsonl'
);

-- Hourly Observations — Parquet (hive-partitioned)
CREATE OR REPLACE EXTERNAL TABLE `project-90eada03-7af6-49f6-ada.air_quality.hourly_observations_parquet_hive`
WITH PARTITION COLUMNS (
    airnow_date DATE
)
OPTIONS (
    format = 'PARQUET',
    uris = ['gs://musa5090-s26-mayaano-data/air_quality/hourly/parquet/*'],
    hive_partition_uri_prefix = 'gs://musa5090-s26-mayaano-data/air_quality/hourly/parquet'
);
