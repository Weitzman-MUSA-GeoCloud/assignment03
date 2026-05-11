-- Part 6 (stretch challenge): Create BigQuery external tables for merged data
--
-- These tables point to the denormalized files where hourly observations
-- have been pre-joined with site location data during the prepare step.
-- Each observation row already includes latitude, longitude, state, etc.
--
-- Use hive partitioning with the airnow_date partition key.
--
-- Note: Replace project-c2678cb1-beed-4261-88e with your GCP project ID throughout.


-- Merged Hourly + Sites — CSV (hive-partitioned)
CREATE OR REPLACE EXTERNAL TABLE `project-c2678cb1-beed-4261-88e.air_quality.hourly_with_sites_csv`
WITH PARTITION COLUMNS (
  airnow_date DATE
)
OPTIONS (
  format = 'CSV',
  skip_leading_rows = 1,
  hive_partition_uri_prefix = 'gs://musa5090-s26-lingxuangao-data/air_quality/hourly_with_sites/csv',
  uris = ['gs://musa5090-s26-lingxuangao-data/air_quality/hourly_with_sites/csv/*']
);


-- Merged Hourly + Sites — JSON-L (hive-partitioned)
CREATE OR REPLACE EXTERNAL TABLE `project-c2678cb1-beed-4261-88e.air_quality.hourly_with_sites_jsonl`
WITH PARTITION COLUMNS (
  airnow_date DATE
)
OPTIONS (
  format = 'NEWLINE_DELIMITED_JSON',
  hive_partition_uri_prefix = 'gs://musa5090-s26-lingxuangao-data/air_quality/hourly_with_sites/jsonl',
  uris = ['gs://musa5090-s26-lingxuangao-data/air_quality/hourly_with_sites/jsonl/*']
);


-- Merged Hourly + Sites — GeoParquet (hive-partitioned)
-- The geometry column is WKB bytes; use ST_GEOGFROMWKB(geometry) in queries.
CREATE OR REPLACE EXTERNAL TABLE `project-c2678cb1-beed-4261-88e.air_quality.hourly_with_sites_geoparquet`
WITH PARTITION COLUMNS (
  airnow_date DATE
)
OPTIONS (
  format = 'PARQUET',
  hive_partition_uri_prefix = 'gs://musa5090-s26-lingxuangao-data/air_quality/hourly_with_sites/geoparquet',
  uris = ['gs://musa5090-s26-lingxuangao-data/air_quality/hourly_with_sites/geoparquet/*']
);
