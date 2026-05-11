-- Part 4: Create BigQuery external tables
--
-- Create these tables in a dataset named `air_quality`.
-- Use wildcard URIs for the hourly data tables so a single table
-- spans all 31 days of files.
--
-- After creating the tables, verify they work by running:
--     SELECT count(*) FROM air_quality.<table_name>;
--
-- Note: Replace project-c2678cb1-beed-4261-88e with your GCP project ID throughout.


-- Hourly Observations — CSV
CREATE OR REPLACE EXTERNAL TABLE `project-c2678cb1-beed-4261-88e.air_quality.hourly_observations_csv`
OPTIONS (
  format = 'CSV',
  skip_leading_rows = 1,
  uris = ['gs://musa5090-s26-lingxuangao-data/air_quality/hourly/*.csv']
);


-- Hourly Observations — JSON-L
CREATE OR REPLACE EXTERNAL TABLE `project-c2678cb1-beed-4261-88e.air_quality.hourly_observations_jsonl`
OPTIONS (
  format = 'NEWLINE_DELIMITED_JSON',
  uris = ['gs://musa5090-s26-lingxuangao-data/air_quality/hourly/*.jsonl']
);


-- Hourly Observations — Parquet
CREATE OR REPLACE EXTERNAL TABLE `project-c2678cb1-beed-4261-88e.air_quality.hourly_observations_parquet`
OPTIONS (
  format = 'PARQUET',
  uris = ['gs://musa5090-s26-lingxuangao-data/air_quality/hourly/*.parquet']
);


-- Site Locations — CSV
CREATE OR REPLACE EXTERNAL TABLE `project-c2678cb1-beed-4261-88e.air_quality.site_locations_csv`
OPTIONS (
  format = 'CSV',
  skip_leading_rows = 1,
  uris = ['gs://musa5090-s26-lingxuangao-data/air_quality/sites/site_locations.csv']
);


-- Site Locations — JSON-L
CREATE OR REPLACE EXTERNAL TABLE `project-c2678cb1-beed-4261-88e.air_quality.site_locations_jsonl`
OPTIONS (
  format = 'NEWLINE_DELIMITED_JSON',
  uris = ['gs://musa5090-s26-lingxuangao-data/air_quality/sites/site_locations.jsonl']
);


-- Site Locations — GeoParquet
-- The geometry column is stored as WKB bytes (GeoParquet spec).
-- Use ST_GEOGFROMWKB(geometry) in queries to convert to GEOGRAPHY.
CREATE OR REPLACE EXTERNAL TABLE `project-c2678cb1-beed-4261-88e.air_quality.site_locations_geoparquet`
OPTIONS (
  format = 'PARQUET',
  uris = ['gs://musa5090-s26-lingxuangao-data/air_quality/sites/site_locations.geoparquet']
);


-- Row count verification queries (run after creating tables):
-- SELECT count(*) FROM `project-c2678cb1-beed-4261-88e.air_quality.hourly_observations_csv`;
-- SELECT count(*) FROM `project-c2678cb1-beed-4261-88e.air_quality.hourly_observations_jsonl`;
-- SELECT count(*) FROM `project-c2678cb1-beed-4261-88e.air_quality.hourly_observations_parquet`;


-- Cross-table join query:
-- Average PM2.5 by state for July 15, 2024,
-- joining hourly observations with site locations to get state info.
SELECT
  s.StateAbbreviation,
  ROUND(AVG(CAST(h.value AS FLOAT64)), 2) AS avg_pm25
FROM `project-c2678cb1-beed-4261-88e.air_quality.hourly_observations_csv` AS h
JOIN `project-c2678cb1-beed-4261-88e.air_quality.site_locations_csv` AS s
  ON h.aqsid = s.AQSID
WHERE h.parameter_name = 'PM2.5'
  AND h.valid_date = '07/15/2024'
GROUP BY s.StateAbbreviation
ORDER BY avg_pm25 DESC;
