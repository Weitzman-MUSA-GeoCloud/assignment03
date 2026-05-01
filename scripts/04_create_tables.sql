-- Part 4: BigQuery external tables.


-- Dataset

CREATE SCHEMA IF NOT EXISTS `musa5090-assignment3.air_quality`
OPTIONS (
  location = 'US'
);


-- Hourly observations

CREATE OR REPLACE EXTERNAL TABLE `musa5090-assignment3.air_quality.hourly_observations_csv` (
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
OPTIONS (
  format = 'CSV',
  uris = ['gs://musa5090-s26-sereinx11-data/air_quality/hourly/*.csv'],
  skip_leading_rows = 1
);

CREATE OR REPLACE EXTERNAL TABLE `musa5090-assignment3.air_quality.hourly_observations_jsonl` (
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
OPTIONS (
  format = 'NEWLINE_DELIMITED_JSON',
  uris = ['gs://musa5090-s26-sereinx11-data/air_quality/hourly/*.jsonl']
);

CREATE OR REPLACE EXTERNAL TABLE `musa5090-assignment3.air_quality.hourly_observations_parquet`
OPTIONS (
  format = 'PARQUET',
  uris = ['gs://musa5090-s26-sereinx11-data/air_quality/hourly/*.parquet']
);


-- Site locations

CREATE OR REPLACE EXTERNAL TABLE `musa5090-assignment3.air_quality.site_locations_csv` (
  StationID STRING,
  AQSID STRING,
  FullAQSID STRING,
  Parameter STRING,
  MonitorType STRING,
  SiteCode STRING,
  SiteName STRING,
  Status STRING,
  AgencyID STRING,
  AgencyName STRING,
  EPARegion STRING,
  Latitude STRING,
  Longitude STRING,
  Elevation STRING,
  GMTOffset STRING,
  CountryFIPS STRING,
  CBSA_ID STRING,
  CBSA_Name STRING,
  StateAQSCode STRING,
  StateAbbreviation STRING,
  CountyAQSCode STRING,
  CountyName STRING
)
OPTIONS (
  format = 'CSV',
  uris = ['gs://musa5090-s26-sereinx11-data/air_quality/sites/site_locations.csv'],
  skip_leading_rows = 1
);

CREATE OR REPLACE EXTERNAL TABLE `musa5090-assignment3.air_quality.site_locations_jsonl` (
  StationID STRING,
  AQSID STRING,
  FullAQSID STRING,
  Parameter STRING,
  MonitorType STRING,
  SiteCode STRING,
  SiteName STRING,
  Status STRING,
  AgencyID STRING,
  AgencyName STRING,
  EPARegion STRING,
  Latitude STRING,
  Longitude STRING,
  Elevation STRING,
  GMTOffset STRING,
  CountryFIPS STRING,
  CBSA_ID STRING,
  CBSA_Name STRING,
  StateAQSCode STRING,
  StateAbbreviation STRING,
  CountyAQSCode STRING,
  CountyName STRING
)
OPTIONS (
  format = 'NEWLINE_DELIMITED_JSON',
  uris = ['gs://musa5090-s26-sereinx11-data/air_quality/sites/site_locations.jsonl']
);

CREATE OR REPLACE EXTERNAL TABLE `musa5090-assignment3.air_quality.site_locations_geoparquet`
OPTIONS (
  format = 'PARQUET',
  uris = ['gs://musa5090-s26-sereinx11-data/air_quality/sites/site_locations.geoparquet']
);


-- Verification: row counts

SELECT
  'hourly_observations_csv' AS table_name,
  COUNT(*) AS row_count
FROM `musa5090-assignment3.air_quality.hourly_observations_csv`
UNION ALL
SELECT
  'hourly_observations_jsonl' AS table_name,
  COUNT(*) AS row_count
FROM `musa5090-assignment3.air_quality.hourly_observations_jsonl`
UNION ALL
SELECT
  'hourly_observations_parquet' AS table_name,
  COUNT(*) AS row_count
FROM `musa5090-assignment3.air_quality.hourly_observations_parquet`;

SELECT
  'site_locations_csv' AS table_name,
  COUNT(*) AS row_count
FROM `musa5090-assignment3.air_quality.site_locations_csv`
UNION ALL
SELECT
  'site_locations_jsonl' AS table_name,
  COUNT(*) AS row_count
FROM `musa5090-assignment3.air_quality.site_locations_jsonl`
UNION ALL
SELECT
  'site_locations_geoparquet' AS table_name,
  COUNT(*) AS row_count
FROM `musa5090-assignment3.air_quality.site_locations_geoparquet`;


-- Example join: average PM2.5 value by state

SELECT
  s.StateAbbreviation AS state,
  h.parameter_name,
  COUNT(*) AS observation_count,
  AVG(SAFE_CAST(h.value AS FLOAT64)) AS average_value
FROM `musa5090-assignment3.air_quality.hourly_observations_parquet` AS h
JOIN `musa5090-assignment3.air_quality.site_locations_geoparquet` AS s
  ON LPAD(CAST(h.aqsid AS STRING), 9, '0') = LPAD(CAST(s.AQSID AS STRING), 9, '0')
WHERE h.parameter_name = 'PM2.5'
GROUP BY state, h.parameter_name
ORDER BY average_value DESC;
