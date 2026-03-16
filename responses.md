# Assignment 03 Responses

## Part 4: BigQuery External Tables

### Hourly Observations — CSV External Table SQL

```sql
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
```

### Hourly Observations — JSON-L External Table SQL

```sql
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
```

### Hourly Observations — Parquet External Table SQL

```sql
CREATE OR REPLACE EXTERNAL TABLE `musageocloud.air_quality.hourly_observations_parquet`
OPTIONS (
  format = 'PARQUET',
  uris = ['gs://musa5090-s26-yanyang-data/air_quality/hourly/*.parquet']
);
```

### Site Locations — CSV External Table SQL

```sql
CREATE OR REPLACE EXTERNAL TABLE `musageocloud.air_quality.site_locations_csv`
OPTIONS (
  format = 'CSV',
  uris = ['gs://musa5090-s26-yanyang-data/air_quality/sites/site_locations.csv'],
  skip_leading_rows = 1
);
```

### Site Locations — JSON-L External Table SQL

```sql
CREATE OR REPLACE EXTERNAL TABLE `musageocloud.air_quality.site_locations_jsonl`
OPTIONS (
  format = 'NEWLINE_DELIMITED_JSON',
  uris = ['gs://musa5090-s26-yanyang-data/air_quality/sites/site_locations.jsonl']
);
```

### Site Locations — GeoParquet External Table SQL

```sql
CREATE OR REPLACE EXTERNAL TABLE `musageocloud.air_quality.site_locations_geoparquet`
OPTIONS (
  format = 'PARQUET',
  uris = ['gs://musa5090-s26-yanyang-data/air_quality/sites/site_locations.geoparquet']
);
```

### Cross-Table Join Query

```sql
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
```

---

## Part 5: Hive-Partitioned External Tables

### Hourly Observations — CSV (hive-partitioned)

```sql
CREATE OR REPLACE EXTERNAL TABLE `musageocloud.air_quality.hourly_observations_csv_hive`
WITH PARTITION COLUMNS (airnow_date DATE)
OPTIONS (
  format = 'CSV',
  uris = ['gs://musa5090-s26-yanyang-data/air_quality/hourly/csv/airnow_date=*/data.csv'],
  skip_leading_rows = 1,
  hive_partition_uri_prefix = 'gs://musa5090-s26-yanyang-data/air_quality/hourly/csv'
);
```

### Hourly Observations — JSON-L (hive-partitioned)

```sql
CREATE OR REPLACE EXTERNAL TABLE `musageocloud.air_quality.hourly_observations_jsonl_hive`
WITH PARTITION COLUMNS (airnow_date DATE)
OPTIONS (
  format = 'NEWLINE_DELIMITED_JSON',
  uris = ['gs://musa5090-s26-yanyang-data/air_quality/hourly/jsonl/airnow_date=*/data.jsonl'],
  hive_partition_uri_prefix = 'gs://musa5090-s26-yanyang-data/air_quality/hourly/jsonl'
);
```

### Hourly Observations — Parquet (hive-partitioned)

```sql
CREATE OR REPLACE EXTERNAL TABLE `musageocloud.air_quality.hourly_observations_parquet_hive`
WITH PARTITION COLUMNS (airnow_date DATE)
OPTIONS (
  format = 'PARQUET',
  uris = ['gs://musa5090-s26-yanyang-data/air_quality/hourly/parquet/airnow_date=*/data.parquet'],
  hive_partition_uri_prefix = 'gs://musa5090-s26-yanyang-data/air_quality/hourly/parquet'
);
```

---

## Part 6: Analysis & Reflection

### 1. File Sizes

**Hourly data (single day — 2024-07-01):**

| Format  | File Size |
|---------|-----------|
| CSV     | 18.5 MB   |
| JSON-L  | 41.7 MB   |
| Parquet | 0.8 MB    |

**Site locations:**

| Format     | File Size |
|------------|-----------|
| CSV        | 1.0 MB    |
| JSON-L     | 2.8 MB    |
| GeoParquet | 0.5 MB    |

**Analysis:**
Parquet is by far the smallest format because it uses columnar storage with built-in compression. Each column is stored together and compressed as a unit, so repeated values (like parameter names or state codes) compress extremely efficiently. JSON-L is the largest because it repeats every field name as a string key in every single row — for 175,000 rows, that overhead adds up significantly. CSV sits in the middle: it has no repeated field names, but it stores all values as plain text without compression.

### 2. Format Anatomy

**CSV (Comma-Separated Values):**
CSV is a plain-text, row-oriented format. The first row is typically a header with column names, and each subsequent row represents one record with values separated by a delimiter (in this case a pipe `|` in the raw files, converted to commas in our output). It is human-readable and universally supported, but has no built-in data types — everything is stored as text. It also has no compression, so file sizes are relatively large.

**Parquet:**
Parquet is a binary, columnar format. Instead of storing data row by row, it stores all values for each column together. This has two major advantages: first, columnar storage compresses extremely well because similar values are grouped together; second, when a query only needs a few columns, Parquet can skip reading the rest entirely. It also stores schema and data type information within the file, so column names and types don't need to be re-specified at query time.

### 3. Choosing Formats for BigQuery

Parquet is generally preferred over CSV or JSON-L for BigQuery external tables for two reasons:

**Performance:** Parquet's columnar layout means BigQuery only reads the columns a query actually needs. A query like `SELECT AVG(value) WHERE parameter_name = 'PM2.5'` only needs two columns out of nine — with Parquet, BigQuery skips the other seven entirely. With CSV or JSON-L (row-oriented formats), BigQuery must read every column of every row even if most of the data is irrelevant to the query.

**Cost:** BigQuery charges based on the amount of data scanned. Because Parquet files are much smaller (0.8 MB vs 18.5 MB for the same data) and BigQuery can skip unneeded columns, queries over Parquet external tables scan far less data — directly reducing cost.

### 4. Pipeline vs. Warehouse Joins

**Joining at query time in BigQuery (our approach):**
Keeping hourly observations and site locations as separate tables means we store each piece of data only once. The site locations file is ~1 MB — if we embedded coordinates into every observation row, we'd be duplicating that information across 5.8 million rows. Separate tables are also more flexible: if the site locations data is updated, we only need to update one file. The trade-off is that every query that needs coordinates must include a JOIN, which adds some query complexity.

**Joining during the Prepare step (denormalization):**
Producing a single merged file with coordinates included in every observation row makes queries simpler — no JOIN needed. This is useful when query speed is critical or when downstream users aren't comfortable writing JOINs. The trade-off is storage redundancy (coordinates repeated in every row) and less flexibility — if the site data changes, the entire merged dataset must be reprocessed.

**When to prefer each:**
Separate tables (normalize) work well when storage efficiency matters, data is updated at different frequencies, or the data will be used in many different ways. Denormalization makes sense when query simplicity is a priority, the data is relatively static, and the merged output has a clear, single purpose.

### 5. Choosing a Data Source

**a) A parent who wants a dashboard showing current air quality near their child's school:**
I would recommend the **AirNow API**. This use case requires near-real-time data (current conditions, updated hourly), and the parent only needs data for one specific location — a perfect fit for a targeted API query. The AirNow API is designed for exactly this kind of operational, location-specific lookup and does not require downloading bulk files.

**b) An environmental justice advocate identifying neighborhoods with chronically poor or worsening air quality over the past decade:**
I would recommend **AQS bulk downloads**. This use case requires quality-assured historical data going back many years, covering large geographic areas. The AQS bulk CSVs provide annual and daily summaries with full QA/QC, which is essential for trend analysis. The AQS API's rate limits and date-range restrictions make it impractical for pulling a decade of nationwide data; bulk downloads are far more efficient for this scale.

**c) A school administrator who needs automated morning alerts when AQI exceeds a threshold:**
I would recommend building a pipeline on **AirNow hourly files** (or the AirNow API for a simpler setup). The administrator needs current, automated, recurring checks — not historical analysis. The AirNow API is suitable if the system only checks one location each morning. If the system needs to serve many schools or run frequent checks, it would be better to ingest the AirNow hourly bulk files into a private pipeline to avoid hammering the public API with repeated requests.
