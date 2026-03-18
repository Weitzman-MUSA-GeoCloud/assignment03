-- Part 4: Create BigQuery external tables
--
-- Run these in the BigQuery console against your project.
-- Replace project-90eada03-7af6-49f6-ada with your actual GCP project ID.

-- Hourly Observations — CSV
CREATE OR REPLACE EXTERNAL TABLE `project-90eada03-7af6-49f6-ada.air_quality.hourly_observations_csv`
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
OPTIONS (
    format = 'CSV',
    skip_leading_rows = 1,
    uris = ['gs://musa5090-s26-mayaano-data/air_quality/hourly/*.csv']
);

-- Hourly Observations — JSON-L
CREATE OR REPLACE EXTERNAL TABLE `project-90eada03-7af6-49f6-ada.air_quality.hourly_observations_jsonl`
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
OPTIONS (
    format = 'NEWLINE_DELIMITED_JSON',
    uris = ['gs://musa5090-s26-mayaano-data/air_quality/hourly/*.jsonl']
);

-- Hourly Observations — Parquet
CREATE OR REPLACE EXTERNAL TABLE `project-90eada03-7af6-49f6-ada.air_quality.hourly_observations_parquet`
OPTIONS (
    format = 'PARQUET',
    uris = ['gs://musa5090-s26-mayaano-data/air_quality/hourly/*.parquet']
);

-- Site Locations — CSV
CREATE OR REPLACE EXTERNAL TABLE `project-90eada03-7af6-49f6-ada.air_quality.site_locations_csv`
OPTIONS (
    format = 'CSV',
    skip_leading_rows = 1,
    uris = ['gs://musa5090-s26-mayaano-data/air_quality/sites/site_locations.csv']
);

-- Site Locations — JSON-L
CREATE OR REPLACE EXTERNAL TABLE `project-90eada03-7af6-49f6-ada.air_quality.site_locations_jsonl`
OPTIONS (
    format = 'NEWLINE_DELIMITED_JSON',
    uris = ['gs://musa5090-s26-mayaano-data/air_quality/sites/site_locations.jsonl']
);

-- Site Locations — GeoParquet
CREATE OR REPLACE EXTERNAL TABLE `project-90eada03-7af6-49f6-ada.air_quality.site_locations_geoparquet`
OPTIONS (
    format = 'PARQUET',
    uris = ['gs://musa5090-s26-mayaano-data/air_quality/sites/site_locations.geoparquet']
);

-- Cross-table join query:
-- Average PM2.5 by state for 2024-07-01, with site lat/lon
SELECT
    s.StateAbbreviation AS state,
    AVG(h.value) AS avg_pm25,
    COUNT(*) AS observation_count
FROM `project-90eada03-7af6-49f6-ada.air_quality.hourly_observations_parquet` AS h
INNER JOIN `project-90eada03-7af6-49f6-ada.air_quality.site_locations_parquet` AS s
    ON h.aqsid = s.AQSID
WHERE
    h.valid_date = '07/01/24'
    AND h.parameter_name = 'PM2.5'
GROUP BY s.StateAbbreviation
ORDER BY avg_pm25 DESC;
