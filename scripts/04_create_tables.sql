-- Part 4: Create BigQuery external tables
--
-- Create these tables in a dataset named `air_quality`.
-- Use wildcard URIs for the hourly data tables so a single table
-- spans all 31 days of files.
--
-- After creating the tables, verify they work by running:
--     SELECT count(*) FROM air_quality.<table_name>;
--
-- NOTE: Replace 'musa5090-s26-yourname-data' with your actual bucket name.


-- Hourly Observations — CSV
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_csv`
(
  valid_date        STRING,
  valid_time        STRING,
  aqsid             STRING,
  site_name         STRING,
  gmt_offset        STRING,
  parameter_name    STRING,
  reporting_units   STRING,
  value             STRING,
  data_source       STRING
)
OPTIONS (
  format            = 'CSV',
  uris              = ['gs://musa5090-s26-xiaoqing-data/air_quality/hourly/*.csv'],
  skip_leading_rows = 1
);


-- Hourly Observations — JSON-L
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_jsonl`
(
  valid_date        STRING,
  valid_time        STRING,
  aqsid             STRING,
  site_name         STRING,
  gmt_offset        STRING,
  parameter_name    STRING,
  reporting_units   STRING,
  value             STRING,
  data_source       STRING
)
OPTIONS (
  format = 'NEWLINE_DELIMITED_JSON',
  uris   = ['gs://musa5090-s26-xiaoqing-data/air_quality/hourly/*.jsonl']
);


-- Hourly Observations — Parquet
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_parquet`
OPTIONS (
  format = 'PARQUET',
  uris   = ['gs://musa5090-s26-xiaoqing-data/air_quality/hourly/*.parquet']
);


-- Site Locations — CSV
CREATE OR REPLACE EXTERNAL TABLE `air_quality.site_locations_csv`
OPTIONS (
  format            = 'CSV',
  uris              = ['gs://musa5090-s26-xiaoqing-data/air_quality/sites/site_locations.csv'],
  skip_leading_rows = 1
);


-- Site Locations — JSON-L
CREATE OR REPLACE EXTERNAL TABLE `air_quality.site_locations_jsonl`
OPTIONS (
  format = 'NEWLINE_DELIMITED_JSON',
  uris   = ['gs://musa5090-s26-xiaoqing-data/air_quality/sites/site_locations.jsonl']
);


-- Site Locations — GeoParquet
CREATE OR REPLACE EXTERNAL TABLE `air_quality.site_locations_geoparquet`
OPTIONS (
  format = 'PARQUET',
  uris   = ['gs://musa5090-s26-xiaoqing-data/air_quality/sites/site_locations.geoparquet']
);


-- Cross-table join query:
-- Average PM2.5 by state for July 1, 2024, using CSV tables.
SELECT
  sl.StateAbbreviation,
  AVG(CAST(ho.value AS FLOAT64)) AS avg_pm25
FROM `air_quality.hourly_observations_csv` AS ho
JOIN `air_quality.site_locations_csv`      AS sl
  ON ho.aqsid = sl.AQSID
WHERE ho.parameter_name = 'PM2.5'
  AND ho.valid_date      = '07/01/24'
GROUP BY sl.StateAbbreviation
ORDER BY avg_pm25 DESC;
