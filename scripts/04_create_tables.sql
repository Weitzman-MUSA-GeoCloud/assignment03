-- Part 4: Create BigQuery external tables
--
-- Create these tables in a dataset named `air_quality`.
-- Use wildcard URIs for the hourly data tables so a single table
-- spans all 31 days of files.
--
-- After creating the tables, verify they work by running:
--     SELECT count(*) FROM air_quality.<table_name>;


-- Hourly Observations — CSV
-- TODO: Create external table `hourly_observations_csv`
-- pointing to gs://<your-bucket>/air_quality/hourly/*.csv

CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_csv` (
    valid_date STRING,
    valid_time STRING,
    aqsid STRING,
    site_name STRING,
    gmt_offset FLOAT64,
    parameter_name STRING,
    reporting_units STRING,
    `value` FLOAT64,
    data_source STRING
)
OPTIONS (
    format = "CSV",
    uris = ["gs://musa5090-s26-hssherr-data/air_quality/hourly/*.csv"],
    skip_leading_rows = 1
);

-- Hourly Observations — JSON-L
-- TODO: Create external table `hourly_observations_jsonl`
-- pointing to gs://<your-bucket>/air_quality/hourly/*.jsonl

CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_jsonl` (
    valid_date STRING,
    valid_time STRING,
    aqsid STRING,
    site_name STRING,
    gmt_offset FLOAT64,
    parameter_name STRING,
    reporting_units STRING,
    `value` FLOAT64,
    data_source STRING
)
OPTIONS (
    format = "JSON",
    uris = ["gs://musa5090-s26-hssherr-data/air_quality/hourly/*.jsonl"]
);

-- Hourly Observations — Parquet
-- TODO: Create external table `hourly_observations_parquet`
-- pointing to gs://<your-bucket>/air_quality/hourly/*.parquet

CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_parquet`
OPTIONS (
    format = "PARQUET",
    uris = ["gs://musa5090-s26-hssherr-data/air_quality/hourly/*.parquet"]
);

-- Site Locations — CSV
-- TODO: Create external table `site_locations_csv`
-- pointing to gs://<your-bucket>/air_quality/sites/site_locations.csv

CREATE OR REPLACE EXTERNAL TABLE `air_quality.site_locations_csv` (
    stationid STRING,
    aqsid STRING,
    fullaqsid STRING,
    parameter STRING,
    monitortype STRING,
    sitecode STRING,
    sitename STRING,
    status STRING,
    agencyid STRING,
    agencyname STRING,
    eparegion STRING,
    latitude FLOAT64,
    longitude FLOAT64,
    elevation FLOAT64,
    gmtoffset FLOAT64,
    countryfips STRING,
    cbsa_id FLOAT64,
    cbsa_name STRING,
    stateaqscode STRING,
    stateabbreviation STRING,
    countyaqscode STRING,
    countyname STRING
)

OPTIONS (
    format = "CSV",
    uris
    = ["gs://musa5090-s26-hssherr-data/air_quality/sites/site_locations.csv"],
    skip_leading_rows = 1
);

-- Site Locations — JSON-L
-- TODO: Create external table `site_locations_jsonl`
-- pointing to gs://<your-bucket>/air_quality/sites/site_locations.jsonl

CREATE OR REPLACE EXTERNAL TABLE `air_quality.site_locations_jsonl` (
    stationid STRING,
    aqsid STRING,
    fullaqsid STRING,
    parameter STRING,
    monitortype STRING,
    sitecode STRING,
    sitename STRING,
    status STRING,
    agencyid STRING,
    agencyname STRING,
    eparegion STRING,
    latitude FLOAT64,
    longitude FLOAT64,
    elevation FLOAT64,
    gmtoffset FLOAT64,
    countryfips STRING,
    cbsa_id FLOAT64,
    cbsa_name STRING,
    stateaqscode STRING,
    stateabbreviation STRING,
    countyaqscode STRING,
    countyname STRING
)

OPTIONS (
    format = "JSON",
    uris
    = ["gs://musa5090-s26-hssherr-data/air_quality/sites/site_locations.jsonl"]
);

-- Site Locations — GeoParquet
-- TODO: Create external table `site_locations_geoparquet`
-- pointing to gs://<your-bucket>/air_quality/sites/site_locations.geoparquet

CREATE OR REPLACE EXTERNAL TABLE `air_quality.site_locations_geoparquet`
OPTIONS (
    format = "PARQUET",
    uris
    = ["gs://musa5090-s26-hssherr-data/air_quality/sites/site_locations.geoparquet"] -- noqa: L016
);

-- Cross-table join query
-- Write a query that joins hourly observations with site locations
-- to get latitude/longitude for each observation. For example,

WITH h AS (
    SELECT
        aqsid,
        parameter_name,
        value
    FROM `air_quality.hourly_observations_csv`
),

s AS (
    SELECT
        aqsid,
        latitude,
        longitude,
        stateabbreviation
    FROM `air_quality.site_locations_csv`
)

SELECT
    h.* EXCEPT (aqsid),
    s.latitude,
    s.longitude,
    s.stateabbreviation
FROM h
LEFT JOIN s ON h.aqsid = s.aqsid;

-- find the average PM2.5 value by state for a single day.

WITH h AS (
    SELECT
        aqsid,
        parameter_name,
        value
    FROM `air_quality.hourly_observations_csv`
),

s AS (
    SELECT
        aqsid,
        latitude,
        longitude,
        stateabbreviation
    FROM `air_quality.site_locations_csv`
)

SELECT
    s.stateabbreviation,
    ROUND(AVG(h.value), 2) AS avg_pm2_5
FROM h
LEFT JOIN s ON h.aqsid = s.aqsid
WHERE h.parameter_name = "PM2.5"
GROUP BY s.stateabbreviation
