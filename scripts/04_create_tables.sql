-- Hourly Observations — CSV
CREATE OR REPLACE EXTERNAL TABLE air_quality.hourly_observations_csv
OPTIONS (
    format = 'CSV',
    uris = ['gs://musa5090-s26-sidneyjeffries-data/air_quality/hourly/*.csv'],
    skip_leading_rows = 1
);

-- Hourly Observations — JSON-L
CREATE OR REPLACE EXTERNAL TABLE air_quality.hourly_observations_jsonl
OPTIONS (
    format = 'NEWLINE_DELIMITED_JSON',
    uris = ['gs://musa5090-s26-sidneyjeffries-data/air_quality/hourly/*.jsonl']
);

-- Hourly Observations — Parquet
CREATE OR REPLACE EXTERNAL TABLE air_quality.hourly_observations_parquet
OPTIONS (
    format = 'PARQUET',
    uris = ['gs://musa5090-s26-sidneyjeffries-data/air_quality/hourly/*.parquet']
);

-- Site Locations — CSV
CREATE OR REPLACE EXTERNAL TABLE air_quality.site_locations_csv
OPTIONS (
    format = 'CSV',
    uris = ['gs://musa5090-s26-sidneyjeffries-data/air_quality/sites/site_locations.csv'],
    skip_leading_rows = 1
);

-- Site Locations — JSON-L
CREATE OR REPLACE EXTERNAL TABLE air_quality.site_locations_jsonl
OPTIONS (
    format = 'NEWLINE_DELIMITED_JSON',
    uris = ['gs://musa5090-s26-sidneyjeffries-data/air_quality/sites/site_locations.jsonl']
);

-- Site Locations — GeoParquet
CREATE OR REPLACE EXTERNAL TABLE air_quality.site_locations_geoparquet
OPTIONS (
    format = 'PARQUET',
    uris = ['gs://musa5090-s26-sidneyjeffries-data/air_quality/sites/site_locations.geoparquet']
);

-- Cross-table join: average PM2.5 by state for 2024-07-01
SELECT
    SUBSTR(o.aqsid, 1, 2)       AS state_code,
    AVG(o.value)                AS avg_pm25,
    COUNT(*)                    AS observation_count
FROM air_quality.hourly_observations_parquet AS o
JOIN air_quality.site_locations_csv AS s
    ON o.aqsid = s.AQSID
WHERE o.parameter_name = 'PM2.5'
  AND o.valid_date = '07/01/2024'
GROUP BY state_code
ORDER BY avg_pm25 DESC;