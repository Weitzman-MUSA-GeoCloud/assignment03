-- Part 4: Create BigQuery external tables
--
-- Create these tables in a dataset named `air_quality`.
-- Replace `<your-project>` with your GCP project ID and the bucket
-- name with the one you used in scripts/03_upload_to_gcs.py.
--
-- After creating the tables, verify they work by running:
--     SELECT count(*) FROM air_quality.<table_name>;


-- ---------------------------------------------------------------
-- Hourly Observations — CSV
-- ---------------------------------------------------------------
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_csv`
OPTIONS (
  format = 'CSV',
  uris = ['gs://musa5090-s26-zhanchaoyang-data/air_quality/hourly/*.csv'],
  skip_leading_rows = 1
);


-- ---------------------------------------------------------------
-- Hourly Observations — JSON-L
-- ---------------------------------------------------------------
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_jsonl`
OPTIONS (
  format = 'JSON',
  uris = ['gs://musa5090-s26-zhanchaoyang-data/air_quality/hourly/*.jsonl']
);


-- ---------------------------------------------------------------
-- Hourly Observations — Parquet
-- ---------------------------------------------------------------
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_parquet`
OPTIONS (
  format = 'PARQUET',
  uris = ['gs://musa5090-s26-zhanchaoyang-data/air_quality/hourly/*.parquet']
);


-- ---------------------------------------------------------------
-- Site Locations — CSV
-- ---------------------------------------------------------------
CREATE OR REPLACE EXTERNAL TABLE `air_quality.site_locations_csv`
OPTIONS (
  format = 'CSV',
  uris = ['gs://musa5090-s26-zhanchaoyang-data/air_quality/sites/site_locations.csv'],
  skip_leading_rows = 1
);


-- ---------------------------------------------------------------
-- Site Locations — JSON-L
-- ---------------------------------------------------------------
CREATE OR REPLACE EXTERNAL TABLE `air_quality.site_locations_jsonl`
OPTIONS (
  format = 'JSON',
  uris = ['gs://musa5090-s26-zhanchaoyang-data/air_quality/sites/site_locations.jsonl']
);


-- ---------------------------------------------------------------
-- Site Locations — GeoParquet
-- ---------------------------------------------------------------
CREATE OR REPLACE EXTERNAL TABLE `air_quality.site_locations_geoparquet`
OPTIONS (
  format = 'PARQUET',
  uris = ['gs://musa5090-s26-zhanchaoyang-data/air_quality/sites/site_locations.geoparquet']
);


-- ---------------------------------------------------------------
-- Cross-table join: average PM2.5 by state on 2024-07-15.
-- Joins hourly observations to site locations to bring in lat/lon
-- and state, then aggregates by state.
-- ---------------------------------------------------------------
SELECT
  s.StateAbbreviation AS state,
  COUNT(*)            AS observation_count,
  AVG(SAFE_CAST(h.value AS FLOAT64)) AS avg_pm25
FROM `air_quality.hourly_observations_parquet` AS h
JOIN `air_quality.site_locations_geoparquet`   AS s
  ON h.aqsid = s.AQSID
WHERE h.parameter_name = 'PM2.5'
  AND h.valid_date = '07/15/24'
  AND s.CountryFIPS  = 'US'
GROUP BY state
ORDER BY avg_pm25 DESC;
