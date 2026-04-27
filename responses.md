# Assignment 03 Responses

## Part 4: BigQuery External Tables

### Hourly Observations — CSV External Table SQL

```sql
CREATE SCHEMA IF NOT EXISTS `musa5090-assignment3.air_quality`
OPTIONS (
  location = 'US'
);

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
```

### Hourly Observations — JSON-L External Table SQL

```sql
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
```

### Hourly Observations — Parquet External Table SQL

```sql
CREATE OR REPLACE EXTERNAL TABLE `musa5090-assignment3.air_quality.hourly_observations_parquet`
OPTIONS (
  format = 'PARQUET',
  uris = ['gs://musa5090-s26-sereinx11-data/air_quality/hourly/*.parquet']
);
```

### Site Locations — CSV External Table SQL

```sql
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
```

### Site Locations — JSON-L External Table SQL

```sql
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
```

### Site Locations — GeoParquet External Table SQL

```sql
CREATE OR REPLACE EXTERNAL TABLE `musa5090-assignment3.air_quality.site_locations_geoparquet`
OPTIONS (
  format = 'PARQUET',
  uris = ['gs://musa5090-s26-sereinx11-data/air_quality/sites/site_locations.geoparquet']
);
```

### Cross-Table Join Query

```sql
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
```

---

## Part 5: Hive-Partitioned External Tables

### Hourly Observations — CSV (hive-partitioned)

```sql
CREATE OR REPLACE EXTERNAL TABLE `musa5090-assignment3.air_quality.hourly_observations_csv_hive`
(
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
WITH PARTITION COLUMNS
(
  airnow_date STRING
)
OPTIONS (
  format = 'CSV',
  uris = ['gs://musa5090-s26-sereinx11-data/air_quality/hourly/csv/*'],
  hive_partition_uri_prefix = 'gs://musa5090-s26-sereinx11-data/air_quality/hourly/csv/',
  skip_leading_rows = 1
);
```

### Hourly Observations — JSON-L (hive-partitioned)

```sql
CREATE OR REPLACE EXTERNAL TABLE `musa5090-assignment3.air_quality.hourly_observations_jsonl_hive`
(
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
WITH PARTITION COLUMNS
(
  airnow_date STRING
)
OPTIONS (
  format = 'NEWLINE_DELIMITED_JSON',
  uris = ['gs://musa5090-s26-sereinx11-data/air_quality/hourly/jsonl/*'],
  hive_partition_uri_prefix = 'gs://musa5090-s26-sereinx11-data/air_quality/hourly/jsonl/'
);
```

### Hourly Observations — Parquet (hive-partitioned)

```sql
CREATE OR REPLACE EXTERNAL TABLE `musa5090-assignment3.air_quality.hourly_observations_parquet_hive`
WITH PARTITION COLUMNS
(
  airnow_date STRING
)
OPTIONS (
  format = 'PARQUET',
  uris = ['gs://musa5090-s26-sereinx11-data/air_quality/hourly/parquet/*'],
  hive_partition_uri_prefix = 'gs://musa5090-s26-sereinx11-data/air_quality/hourly/parquet/'
);
```

---

## Part 6: Analysis & Reflection

### 1. File Sizes

**Hourly data (single day, 2024-07-01):**

| Format | File | Size (bytes) | Size (MiB) |
|--------|------|--------------|------------|
| CSV | `data/prepared/hourly/2024-07-01.csv` | 17,895,126 | 17.07 |
| JSON-L | `data/prepared/hourly/2024-07-01.jsonl` | 43,894,558 | 41.86 |
| Parquet | `data/prepared/hourly/2024-07-01.parquet` | 816,200 | 0.78 |

**Site locations:**

| Format | File | Size (bytes) | Size (MiB) |
|--------|------|--------------|------------|
| CSV | `data/prepared/sites/site_locations.csv` | 1,044,900 | 1.00 |
| JSON-L | `data/prepared/sites/site_locations.jsonl` | 2,932,878 | 2.80 |
| GeoParquet | `data/prepared/sites/site_locations.geoparquet` | 483,210 | 0.46 |

JSON-L is the largest because each row repeats field names. CSV is smaller but still plain text. Parquet and GeoParquet are much smaller because they are compressed, binary, and column-oriented.

### 2. Format Anatomy

CSV is a row-based text format with comma-separated values and an optional header. JSON-L is also row-based, but each line is a JSON object with field names and values. Parquet is a binary columnar format that stores schema and compression metadata. GeoParquet extends Parquet by adding geospatial metadata and a geometry column.

### 3. Choosing Formats for BigQuery

Parquet is usually the best format for BigQuery external tables because it is compressed, columnar, and schema-aware. BigQuery can read only the columns needed for a query, which can reduce scan cost and improve performance. CSV and JSON-L are easier to inspect manually, but they require more parsing and are less efficient for analytical queries.

### 4. Pipeline vs. Warehouse Joins

Keeping observations and site locations as separate tables avoids repeating site metadata on every hourly record and keeps the pipeline outputs cleaner. The tradeoff is that analyses requiring location attributes need a BigQuery join. Joining during the prepare step would make querying simpler, but it would create larger denormalized files and make updates harder if site metadata or join logic changes.

### 5. Choosing a Data Source

**a) A parent who wants a dashboard showing current air quality near their child's school:**

I would use the AirNow API because this use case needs current, low-latency air quality information.

**b) An environmental justice advocate identifying neighborhoods with chronically poor air quality over the past decade:**

I would use AQS bulk downloads or the AQS API because this use case needs quality-assured historical data for long-term trend and policy analysis.

**c) A school administrator who needs automated morning alerts when AQI exceeds a threshold:**

I would use the AirNow API because the school needs timely operational alerts when current AQI exceeds a threshold.
