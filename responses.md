# Assignment 03 Responses

## Part 4: BigQuery External Tables

### Hourly Observations — CSV External Table SQL

```sql
-- Paste your CREATE EXTERNAL TABLE statement here (use a wildcard URI)
CREATE OR REPLACE EXTERNAL TABLE air_quality.hourly_observations_csv
(
  valid_date STRING,
  valid_time STRING,
  aqsid STRING,
  site_name STRING,
  gmt_offset INT64,
  parameter_name STRING,
  reporting_units STRING,
  value FLOAT64,
  data_source STRING
)
OPTIONS (
  format = 'CSV',
  uris = ['gs://isabelle_musa_5090/air_quality/hourly/*.csv'],
  skip_leading_rows = 1
);
```

### Hourly Observations — JSON-L External Table SQL

```sql
-- Paste your CREATE EXTERNAL TABLE statement here (use a wildcard URI)
CREATE OR REPLACE EXTERNAL TABLE air_quality.hourly_observations_jsonl
OPTIONS (
  format = 'JSON',
  uris = ['gs://isabelle_musa_5090/air_quality/hourly/*.jsonl']
);
```

### Hourly Observations — Parquet External Table SQL

```sql
-- Paste your CREATE EXTERNAL TABLE statement here (use a wildcard URI)
CREATE OR REPLACE EXTERNAL TABLE air_quality.hourly_observations_parquet
OPTIONS (
  format = 'PARQUET',
  uris = ['gs://isabelle_musa_5090/air_quality/hourly/*.parquet']
);
```

### Site Locations — CSV External Table SQL

```sql
-- Paste your CREATE EXTERNAL TABLE statement here
CREATE OR REPLACE EXTERNAL TABLE air_quality.site_locations_csv
OPTIONS (
  format = 'CSV',
  uris = ['gs://isabelle_musa_5090/air_quality/sites/site_locations.csv'],
  skip_leading_rows = 1
);
```

### Site Locations — JSON-L External Table SQL

```sql
-- Paste your CREATE EXTERNAL TABLE statement here
CREATE OR REPLACE EXTERNAL TABLE air_quality.site_locations_jsonl
OPTIONS (
  format = 'JSON',
  uris = ['gs://isabelle_musa_5090/air_quality/sites/site_locations.jsonl']
);
```

### Site Locations — GeoParquet External Table SQL

```sql
-- Paste your CREATE EXTERNAL TABLE statement here
CREATE OR REPLACE EXTERNAL TABLE air_quality.site_locations_geoparquet
OPTIONS (
  format = 'PARQUET',
  uris = ['gs://isabelle_musa_5090/air_quality/sites/site_locations.geoparquet']
);
```

### Cross-Table Join Query

```sql
-- Paste your query that joins hourly observations with site locations here
SELECT COUNT(*) FROM air_quality.hourly_observations_csv;
SELECT COUNT(*) FROM air_quality.hourly_observations_jsonl;
SELECT COUNT(*) FROM air_quality.hourly_observations_parquet;

SELECT
  s.StateAbbreviation AS state,
  AVG(h.value) AS avg_pm25
FROM air_quality.hourly_observations_csv h
JOIN air_quality.site_locations_csv s
ON h.aqsid = s.AQSID
WHERE h.parameter_name = 'PM2.5'
AND h.valid_date = '07/15/24'
GROUP BY state
ORDER BY avg_pm25 DESC;
```


---

## Part 5: Hive-Partitioned External Tables

### Hourly Observations — CSV (hive-partitioned)

```sql
-- Paste your CREATE EXTERNAL TABLE statement with hive partitioning options
CREATE OR REPLACE EXTERNAL TABLE air_quality.hourly_observations_csv_hive
(
  valid_date STRING,
  valid_time STRING,
  aqsid STRING,
  site_name STRING,
  gmt_offset INT64,
  parameter_name STRING,
  reporting_units STRING,
  value FLOAT64,
  data_source STRING
)
WITH PARTITION COLUMNS (
  airnow_date DATE
)
OPTIONS (
  format = 'CSV',
  uris = ['gs://isabelle_musa_5090/air_quality/hourly/csv/airnow_date=*/data.csv'],
  skip_leading_rows = 1,
  hive_partition_uri_prefix = 'gs://isabelle_musa_5090/air_quality/hourly/csv/'
);

```

### Hourly Observations — JSON-L (hive-partitioned)

```sql
-- Paste your CREATE EXTERNAL TABLE statement with hive partitioning options
CREATE OR REPLACE EXTERNAL TABLE air_quality.hourly_observations_jsonl_hive
WITH PARTITION COLUMNS (
  airnow_date DATE
)
OPTIONS (
  format = 'JSON',
  uris = ['gs://isabelle_musa_5090/air_quality/hourly/jsonl/airnow_date=*/data.jsonl'],
  hive_partition_uri_prefix = 'gs://isabelle_musa_5090/air_quality/hourly/jsonl/'
);
```

### Hourly Observations — Parquet (hive-partitioned)

```sql
-- Paste your CREATE EXTERNAL TABLE statement with hive partitioning options
CREATE OR REPLACE EXTERNAL TABLE air_quality.hourly_observations_parquet_hive
WITH PARTITION COLUMNS (
  airnow_date DATE
)
OPTIONS (
  format = 'PARQUET',
  uris = ['gs://isabelle_musa_5090/air_quality/hourly/parquet/airnow_date=*/data.parquet'],
  hive_partition_uri_prefix = 'gs://isabelle_musa_5090/air_quality/hourly/parquet/'
);
```




---

## Part 6: Analysis & Reflection

### 1. File Sizes

**Hourly data (single day):**

| Format  | File Size |
|---------|-----------|
| CSV     |      18080KB     |
| JSON-L  |      42781KB     |
| Parquet |      799KB       |

**Site locations:**

| Format     | File Size |
|------------|-----------|
| CSV        |    1014KB       |
| JSON-L     |    2892KB       |
| GeoParquet |    476KB        |

**Analysis:**
> For both datasets, Parquet/GeoParquet files are the smallest, while JSON-L files are the largest. JSON-L each row as a full JSON object, meaning the field names are repeated for every row, CSV is smaller than JSON-L because it stores only raw values separated by delimiters. Parquet uses a columnar storage format with efficient compression and encoding, allowing repeated values and similar data type to be stored more compactly.

### 2. Format Anatomy

> [Pick two formats and describe their structure. What are the key differences?]

Answer: CSV is a simple text-based format where each row represent a record and columns are separated by delimiters such as commas. It is easy to read and widely supported but it does not store metadata such as data types and does not include built-in compression.

Parquet is a columnar storage format designed for analytical workloads. Instead of stoting data row by row, it stores data by columns, allowing similar values to be stored together. 

### 3. Choosing Formats for BigQuery

> [Why is Parquet preferred over CSV or JSON-L? Consider performance and cost.]

Answer: First, Parquet uses a columnar storage format, which allows BigQuery to read only the columns required for a query rather than scanning the entire dataset. This significantly improves query performance.

Second, Parquet supports built-in compression and encoding, which reduces file size and the amount of data scanned. Since BigQuery pricing is based on the amount of data processed, smaller and more efficient formats like Parquet help reduce query costs.

### 4. Pipeline vs. Warehouse Joins

> [You kept hourly data and site locations as separate tables and joined them in BigQuery. What if you had joined them during the prepare step instead (denormalization)? What are the trade-offs of each approach?]

Keeping the datasets separate and joining them in BigQuery reduces redundancy and makes updates easier, since site information only needs to be stored once. However, it requires joins at query time, which can add complexity and slightly reduce performance. In contrast, merging the data during the prepare step simplifies queries and can improve performance, but it increases file size and makes updates harder because the same site information is repeated in every row.

#### Stretch Challenge (optional)

If you implemented the stretch challenge (scripts `06_prepare`, `06_upload_to_gcs`, `06_create_tables.sql`), paste your SQL statements here:

```sql
-- Merged Hourly + Sites — CSV (hive-partitioned)
```

```sql
-- Merged Hourly + Sites — JSON-L (hive-partitioned)
```

```sql
-- Merged Hourly + Sites — GeoParquet (hive-partitioned)
```

### 5. Choosing a Data Source

For each person below, which air quality data source (AirNow hourly files, AirNow API, AQS bulk downloads, or AQS API) would you recommend, and why?

**a) A parent who wants a dashboard showing current air quality near their child's school:**
> [AirNow API is the best choice because it provides real-time air quality data that can be queried dynamically for a specific location. This makes it ideal for a live dashboard showing current conditions.]

**b) An environmental justice advocate identifying neighborhoods with chronically poor air quality over the past decade:**
> [AQS bulk downloads are the most appropriate because they provide long-term historical air quality data. This allows for trend analysis over many years, which is necessary to identify persistent environmental inequalities.]

**c) A school administrator who needs automated morning alerts when AQI exceeds a threshold:**
> [AirNow API is the best option because it supports real-time data access. This allows automated systems to regularly check AQI levels and trigger alerts when thresholds are exceeded.]
