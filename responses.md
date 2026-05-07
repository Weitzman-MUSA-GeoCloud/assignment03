# Assignment 03 Responses

## Part 4: BigQuery External Tables

### Hourly Observations — CSV External Table SQL

```sql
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
```

### Hourly Observations — JSON-L External Table SQL

```sql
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
```

### Hourly Observations — Parquet External Table SQL

```sql
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_parquet`
OPTIONS (
  format = 'PARQUET',
  uris   = ['gs://musa5090-s26-xiaoqing-data/air_quality/hourly/*.parquet']
);
```

### Site Locations — CSV External Table SQL

```sql
CREATE OR REPLACE EXTERNAL TABLE `air_quality.site_locations_csv`
OPTIONS (
  format            = 'CSV',
  uris              = ['gs://musa5090-s26-xiaoqing-data/air_quality/sites/site_locations.csv'],
  skip_leading_rows = 1
);
```

### Site Locations — JSON-L External Table SQL

```sql
CREATE OR REPLACE EXTERNAL TABLE `air_quality.site_locations_jsonl`
OPTIONS (
  format = 'NEWLINE_DELIMITED_JSON',
  uris   = ['gs://musa5090-s26-xiaoqing-data/air_quality/sites/site_locations.jsonl']
);
```

### Site Locations — GeoParquet External Table SQL

```sql
CREATE OR REPLACE EXTERNAL TABLE `air_quality.site_locations_geoparquet`
OPTIONS (
  format = 'PARQUET',
  uris   = ['gs://musa5090-s26-xiaoqing-data/air_quality/sites/site_locations.geoparquet']
);
```

### Cross-Table Join Query

```sql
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
```

---

## Part 5: Hive-Partitioned External Tables

### Hourly Observations — CSV (hive-partitioned)

```sql
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_csv_hive`
WITH PARTITION COLUMNS (
  airnow_date DATE
)
OPTIONS (
  format                    = 'CSV',
  uris                      = ['gs://musa5090-s26-xiaoqing-data/air_quality/hourly/csv/*'],
  skip_leading_rows         = 1,
  hive_partition_uri_prefix = 'gs://musa5090-s26-xiaoqing-data/air_quality/hourly/csv'
);
```

### Hourly Observations — JSON-L (hive-partitioned)

```sql
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_jsonl_hive`
WITH PARTITION COLUMNS (
  airnow_date DATE
)
OPTIONS (
  format                    = 'NEWLINE_DELIMITED_JSON',
  uris                      = ['gs://musa5090-s26-xiaoqing-data/air_quality/hourly/jsonl/*'],
  hive_partition_uri_prefix = 'gs://musa5090-s26-xiaoqing-data/air_quality/hourly/jsonl'
);
```

### Hourly Observations — Parquet (hive-partitioned)

```sql
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_parquet_hive`
WITH PARTITION COLUMNS (
  airnow_date DATE
)
OPTIONS (
  format                    = 'PARQUET',
  uris                      = ['gs://musa5090-s26-xiaoqing-data/air_quality/hourly/parquet/*'],
  hive_partition_uri_prefix = 'gs://musa5090-s26-xiaoqing-data/air_quality/hourly/parquet'
);
```

---

## Part 6: Analysis & Reflection

### 1. File Sizes

**Hourly data (single day):**

| Format  | File Size |
|---------|-----------|
| CSV     | 17895054  |
| JSON-L  | 43894510  |
| Parquet |  816191   |

**Site locations:**

| Format     | File Size |
|------------|-----------|
| CSV        |  1047811  |
| JSON-L     |  487455   |
| GeoParquet |  2994204  |

**Analysis:**
> [Parquet is the smallest and JSON-L is the largest. Parquet uses binary columnar storage with compression, so it is much more compact. JSON-L repeats field names in every single row, which makes it very large. ]

### 2. Format Anatomy

> [CVS: a plain text format where each row is one record and fields are separated by commas. /simple & easy to read. Parquet: a binary columnar format, so data is stored by column instead of row. /neat but not so good for people to read.]

### 3. Choosing Formats for BigQuery

> [I would choose Parquet beacuse BQ only needs to read the columns in query, not row. So it can save more time by reading columns, which means more efficient. What's more, the file storage of Parquet is much smaller. ]

### 4. Pipeline vs. Warehouse Joins

> [Keeping hourly data and site locations as separate tables and joining them in BigQuery saves storage because the site location data is only stored once. But every query needs a join, which adds some complexity and cost. Pre-joining can make loading faster and simpler.]

#### Stretch Challenge (optional)

If you implemented the stretch challenge (scripts `06_prepare`, `06_upload_to_gcs`, `06_create_tables.sql`), paste your SQL statements here:

```sql
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_with_sites_csv`
WITH PARTITION COLUMNS (
  airnow_date DATE
)
OPTIONS (
  format                      = 'CSV',
  uris                        = ['gs://musa5090-s26-xiaoqing-data/air_quality/hourly_with_sites/csv/*'],
  skip_leading_rows           = 1,
  hive_partition_uri_prefix   = 'gs://musa5090-s26-xiaoqing-data/air_quality/hourly_with_sites/csv'
);
```

```sql
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_with_sites_jsonl`
WITH PARTITION COLUMNS (
  airnow_date DATE
)
OPTIONS (
  format                      = 'NEWLINE_DELIMITED_JSON',
  uris                        = ['gs://musa5090-s26-xiaoqing-data/air_quality/hourly_with_sites/jsonl/*'],
  hive_partition_uri_prefix   = 'gs://musa5090-s26-xiaoqing-data/air_quality/hourly_with_sites/jsonl'
);
```

```sql
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_with_sites_geoparquet`
WITH PARTITION COLUMNS (
  airnow_date DATE
)
OPTIONS (
  format                      = 'PARQUET',
  uris                        = ['gs://musa5090-s26-xiaoqing-data/air_quality/hourly_with_sites/geoparquet/*'],
  hive_partition_uri_prefix   = 'gs://musa5090-s26-xiaoqing-data/air_quality/hourly_with_sites/geoparquet'
);
```

### 5. Choosing a Data Source

For each person below, which air quality data source (AirNow hourly files, AirNow API, AQS bulk downloads, or AQS API) would you recommend, and why?

**a) A parent who wants a dashboard showing current air quality near their child's school:**
> [I woudl go with the AirNow API. The parent just wants to open a dashboard and see what the air quality is like right now near their kid's school. The API gives you real-time data and you can filter by location pretty easily, so it's a natural fit. No need to deal with downloading huge files every hour.]

**b) An environmental justice advocate identifying neighborhoods with chronically poor air quality over the past decade:**
> [For this one I'd recommend AQS bulk downloads. The advocate needs to look at trends over like 10 years, so they need a solid historical archive with validated data. AQS has that going back a long time. AirNow is more focused on current conditions, so it's not really the right tool for this kind of long-term analysis.]

**c) A school administrator who needs automated morning alerts when AQI exceeds a threshold:**
> [ I'd use the AirNow API again. The school admin needs something that can run automatically every morning and send an alert if AQI is too high. The API is perfect for this because i can just set up a script to call it on a schedule and check the threshold. Much simpler than downloading and parsing bulk files every day.]
