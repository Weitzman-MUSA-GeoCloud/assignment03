-- Part 4: Create BigQuery external tables
--
-- Create these tables in a dataset named `air_quality`.
-- Use wildcard URIs for the hourly data tables so a single table
-- spans all 31 days of files.
--
-- After creating the tables, verify they work by running:
--     SELECT count(*) FROM air_quality.<table_name>;


-- Hourly observations: CSV
CREATE OR REPLACE EXTERNAL TABLE `musageocloud.air_quality.hourly_observations_csv`
(
  valid_date STRING,
  valid_time STRING,
  aqsid STRING,
  site_name STRING,
  gmt_offset STRING,
  parameter_name STRING,
  reporting_units STRING,
  value FLOAT64,
  data_source STRING
)
OPTIONS (
  format = 'CSV',
  uris = ['gs://musa5090-s26-yanyang-data/air_quality/hourly/*.csv'],
  skip_leading_rows = 1
);

-- Hourly observations: JSON-L
CREATE OR REPLACE EXTERNAL TABLE `musageocloud.air_quality.hourly_observations_jsonl`
(
  valid_date STRING,
  valid_time STRING,
  aqsid STRING,
  site_name STRING,
  gmt_offset STRING,
  parameter_name STRING,
  reporting_units STRING,
  value FLOAT64,
  data_source STRING
)
OPTIONS (
  format = 'NEWLINE_DELIMITED_JSON',
  uris = ['gs://musa5090-s26-yanyang-data/air_quality/hourly/*.jsonl']
);

-- Hourly observations: Parquet
CREATE OR REPLACE EXTERNAL TABLE `musageocloud.air_quality.hourly_observations_parquet`
OPTIONS (
  format = 'PARQUET',
  uris = ['gs://musa5090-s26-yanyang-data/air_quality/hourly/*.parquet']
);

-- Site locations: CSV
CREATE OR REPLACE EXTERNAL TABLE `musageocloud.air_quality.site_locations_csv`
OPTIONS (
  format = 'CSV',
  uris = ['gs://musa5090-s26-yanyang-data/air_quality/sites/site_locations.csv'],
  skip_leading_rows = 1
);

-- Site locations: JSON-L
CREATE OR REPLACE EXTERNAL TABLE `musageocloud.air_quality.site_locations_jsonl`
OPTIONS (
  format = 'NEWLINE_DELIMITED_JSON',
  uris = ['gs://musa5090-s26-yanyang-data/air_quality/sites/site_locations.jsonl']
);

-- Site locations: GeoParquet
CREATE OR REPLACE EXTERNAL TABLE `musageocloud.air_quality.site_locations_geoparquet`
OPTIONS (
  format = 'PARQUET',
  uris = ['gs://musa5090-s26-yanyang-data/air_quality/sites/site_locations.geoparquet']
);

-- Cross-table join query:
-- Join hourly observations with site locations to get latitude/longitude.
-- Find the average PM2.5 value by state for July 1, 2024.
SELECT
  s.StateAbbreviation,
  AVG(h.value) AS avg_pm25
FROM `musageocloud.air_quality.hourly_observations_csv` AS h
JOIN `musageocloud.air_quality.site_locations_csv` AS s
  ON h.aqsid = s.AQSID
WHERE h.parameter_name = 'PM2.5'
  AND h.valid_date = '07/01/24'
GROUP BY s.StateAbbreviation
ORDER BY avg_pm25 DESC;
