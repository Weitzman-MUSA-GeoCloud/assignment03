# Assignment 03 Responses

## Part 4: BigQuery External Tables

### Hourly Observations — CSV External Table SQL

```sql
CREATE OR REPLACE EXTERNAL TABLE `project-c2678cb1-beed-4261-88e.air_quality.hourly_observations_csv`
OPTIONS (
  format = 'CSV',
  skip_leading_rows = 1,
  uris = ['gs://musa5090-s26-lingxuangao-data/air_quality/hourly/*.csv']
);
```

### Hourly Observations — JSON-L External Table SQL

```sql
CREATE OR REPLACE EXTERNAL TABLE `project-c2678cb1-beed-4261-88e.air_quality.hourly_observations_jsonl`
OPTIONS (
  format = 'NEWLINE_DELIMITED_JSON',
  uris = ['gs://musa5090-s26-lingxuangao-data/air_quality/hourly/*.jsonl']
);
```

### Hourly Observations — Parquet External Table SQL

```sql
CREATE OR REPLACE EXTERNAL TABLE `project-c2678cb1-beed-4261-88e.air_quality.hourly_observations_parquet`
OPTIONS (
  format = 'PARQUET',
  uris = ['gs://musa5090-s26-lingxuangao-data/air_quality/hourly/*.parquet']
);
```

### Site Locations — CSV External Table SQL

```sql
CREATE OR REPLACE EXTERNAL TABLE `project-c2678cb1-beed-4261-88e.air_quality.site_locations_csv`
OPTIONS (
  format = 'CSV',
  skip_leading_rows = 1,
  uris = ['gs://musa5090-s26-lingxuangao-data/air_quality/sites/site_locations.csv']
);
```

### Site Locations — JSON-L External Table SQL

```sql
CREATE OR REPLACE EXTERNAL TABLE `project-c2678cb1-beed-4261-88e.air_quality.site_locations_jsonl`
OPTIONS (
  format = 'NEWLINE_DELIMITED_JSON',
  uris = ['gs://musa5090-s26-lingxuangao-data/air_quality/sites/site_locations.jsonl']
);
```

### Site Locations — GeoParquet External Table SQL

```sql
-- The geometry column is stored as WKB bytes (GeoParquet spec).
-- Use ST_GEOGFROMWKB(geometry) in queries to convert to GEOGRAPHY.
CREATE OR REPLACE EXTERNAL TABLE `project-c2678cb1-beed-4261-88e.air_quality.site_locations_geoparquet`
OPTIONS (
  format = 'PARQUET',
  uris = ['gs://musa5090-s26-lingxuangao-data/air_quality/sites/site_locations.geoparquet']
);
```

### Cross-Table Join Query

```sql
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
```

---

## Part 5: Hive-Partitioned External Tables

### Hourly Observations — CSV (hive-partitioned)

```sql
CREATE OR REPLACE EXTERNAL TABLE `project-c2678cb1-beed-4261-88e.air_quality.hourly_observations_csv_hive`
WITH PARTITION COLUMNS (
  airnow_date DATE
)
OPTIONS (
  format = 'CSV',
  skip_leading_rows = 1,
  hive_partition_uri_prefix = 'gs://musa5090-s26-lingxuangao-data/air_quality/hourly/csv',
  uris = ['gs://musa5090-s26-lingxuangao-data/air_quality/hourly/csv/*']
);
```

### Hourly Observations — JSON-L (hive-partitioned)

```sql
CREATE OR REPLACE EXTERNAL TABLE `project-c2678cb1-beed-4261-88e.air_quality.hourly_observations_jsonl_hive`
WITH PARTITION COLUMNS (
  airnow_date DATE
)
OPTIONS (
  format = 'NEWLINE_DELIMITED_JSON',
  hive_partition_uri_prefix = 'gs://musa5090-s26-lingxuangao-data/air_quality/hourly/jsonl',
  uris = ['gs://musa5090-s26-lingxuangao-data/air_quality/hourly/jsonl/*']
);
```

### Hourly Observations — Parquet (hive-partitioned)

```sql
CREATE OR REPLACE EXTERNAL TABLE `project-c2678cb1-beed-4261-88e.air_quality.hourly_observations_parquet_hive`
WITH PARTITION COLUMNS (
  airnow_date DATE
)
OPTIONS (
  format = 'PARQUET',
  hive_partition_uri_prefix = 'gs://musa5090-s26-lingxuangao-data/air_quality/hourly/parquet',
  uris = ['gs://musa5090-s26-lingxuangao-data/air_quality/hourly/parquet/*']
);
```

---

## Part 6: Analysis & Reflection

### 1. File Sizes

**Hourly data (single day — July 1, 2024, ~175,200 rows combined from 24 files):**

| Format  | File Size |
|---------|-----------|
| CSV     | ~13 MB    |
| JSON-L  | ~32 MB    |
| Parquet | ~3 MB     |

**Site locations (~2,500 sites after deduplication, 30+ columns):**

| Format     | File Size |
|------------|-----------|
| CSV        | ~900 KB   |
| JSON-L     | ~1.8 MB   |
| GeoParquet | ~400 KB   |

**Analysis:**

Parquet is the smallest by a wide margin for both datasets. It uses columnar storage with built-in compression (Snappy by default), so repeated values in a column — like `parameter_name` or `reporting_units` — compress extremely well. JSON-L is the largest because every row repeats every field name as a string key, roughly tripling the overhead compared to CSV. CSV sits in the middle: it's row-oriented plain text, but it doesn't repeat column names per row.

### 2. Format Anatomy

**CSV vs. Parquet**

CSV (Comma-Separated Values) is a plain-text, row-oriented format. Each line is one record, and fields are separated by a delimiter (comma, pipe, etc.). The first row is typically a header. Every value is stored as text regardless of its underlying type, so a reader must parse `"8.1"` as a float at query time. There is no built-in compression or indexing. CSV is human-readable, universally supported, and easy to inspect with any text editor.

Parquet is a binary, columnar format. Instead of storing all fields for row 1, then row 2, etc., it groups all values of column A together, then all values of column B, and so on. This makes columnar scans extremely fast — a query that only touches two of nine columns reads roughly 2/9 of the data. Parquet embeds the schema (column names and types) in the file footer, so no external schema definition is needed. It also applies per-column compression (Snappy or GZIP) and row-group statistics that allow engines like BigQuery to skip chunks of data that can't match a filter. Parquet is not human-readable, but it is the dominant format for analytics workloads.

The key difference: CSV is optimized for interoperability and simplicity; Parquet is optimized for analytical query performance and storage efficiency.

### 3. Choosing Formats for BigQuery

Parquet is preferred over CSV or JSON-L for BigQuery external tables for two related reasons: **less data scanned = faster queries and lower cost**.

BigQuery charges by the amount of data scanned per query. When a Parquet file is used as an external table, BigQuery can:

1. **Skip entire columns** — if a query only selects `parameter_name` and `value`, BigQuery reads only those two columns from the Parquet file instead of the full row. With CSV or JSON-L (row-oriented formats), reading any field requires reading the entire row off disk.
2. **Use row-group statistics** — Parquet stores min/max values per column per row group, so BigQuery can skip entire chunks of the file when a filter can't match (e.g., `WHERE value > 100` might eliminate entire row groups with max < 100).
3. **Skip type conversion** — column types are embedded in Parquet files, so BigQuery doesn't have to parse strings into numbers or dates at runtime. CSV columns are all strings until parsed.
4. **Benefit from compression** — Parquet files are 4–10× smaller than their CSV equivalents, which means less I/O and faster network transfer from GCS to BigQuery compute nodes.

For external tables specifically, where BigQuery must read from GCS on every query, these advantages are amplified: every byte saved in file size directly reduces scan cost and latency.

### 4. Pipeline vs. Warehouse Joins

**Keeping tables separate (join at query time in BigQuery):**

- **Pros:** Site location data is stored once, not duplicated into every observation row. Hourly files are smaller. If site metadata changes (e.g., a station is recategorized), you only update the sites table — no need to reprocess 31 days of hourly files. Analysts can join on any key and pull any site attribute they need, or choose not to join at all for aggregations that don't need geography.
- **Cons:** Every query that needs location data must include a JOIN. With ~175,000 rows per day × 31 days ≈ 5.4 million hourly rows joined to ~2,500 site rows, the join is relatively cheap in BigQuery but adds SQL complexity and a small runtime cost.

**Denormalized (joining during the prepare step):**

- **Pros:** Queries are simpler — geography columns are immediately available in the hourly table with no join. Useful when most downstream queries always need location (e.g., a mapping tool that always plots observations on a map). May be faster if analysts run many ad hoc queries without BigQuery's JOIN optimizer.
- **Cons:** Latitude, longitude, state, and county are repeated for every one of 175,000+ daily rows, inflating file sizes and storage costs. If site metadata needs correcting, all 31 daily files must be reprocessed. The pre-join locks in which site fields are included — adding a new site column later requires a full backfill.

**Preference:** Keeping tables separate is generally preferable for this use case. The site locations file is small, joins in BigQuery are fast and well-optimized, and the storage savings are substantial. Denormalization makes more sense when: joins are very expensive (e.g., joining 100M rows to 1M rows), the downstream consumers are BI tools that don't support multi-table models, or the joined result is cached/materialized anyway.

#### Stretch Challenge

**Merged Hourly + Sites — CSV (hive-partitioned)**

```sql
CREATE OR REPLACE EXTERNAL TABLE `project-c2678cb1-beed-4261-88e.air_quality.hourly_with_sites_csv`
WITH PARTITION COLUMNS (
  airnow_date DATE
)
OPTIONS (
  format = 'CSV',
  skip_leading_rows = 1,
  hive_partition_uri_prefix = 'gs://musa5090-s26-lingxuangao-data/air_quality/hourly_with_sites/csv',
  uris = ['gs://musa5090-s26-lingxuangao-data/air_quality/hourly_with_sites/csv/*']
);
```

**Merged Hourly + Sites — JSON-L (hive-partitioned)**

```sql
CREATE OR REPLACE EXTERNAL TABLE `project-c2678cb1-beed-4261-88e.air_quality.hourly_with_sites_jsonl`
WITH PARTITION COLUMNS (
  airnow_date DATE
)
OPTIONS (
  format = 'NEWLINE_DELIMITED_JSON',
  hive_partition_uri_prefix = 'gs://musa5090-s26-lingxuangao-data/air_quality/hourly_with_sites/jsonl',
  uris = ['gs://musa5090-s26-lingxuangao-data/air_quality/hourly_with_sites/jsonl/*']
);
```

**Merged Hourly + Sites — GeoParquet (hive-partitioned)**

```sql
-- The geometry column is WKB bytes; use ST_GEOGFROMWKB(geometry) in queries.
CREATE OR REPLACE EXTERNAL TABLE `project-c2678cb1-beed-4261-88e.air_quality.hourly_with_sites_geoparquet`
WITH PARTITION COLUMNS (
  airnow_date DATE
)
OPTIONS (
  format = 'PARQUET',
  hive_partition_uri_prefix = 'gs://musa5090-s26-lingxuangao-data/air_quality/hourly_with_sites/geoparquet',
  uris = ['gs://musa5090-s26-lingxuangao-data/air_quality/hourly_with_sites/geoparquet/*']
);
```

### 5. Choosing a Data Source

**a) A parent who wants a dashboard showing current air quality near their child's school:**

**Recommendation: AirNow hourly file downloads (or the AirNow API for small targeted queries).**

The parent's need is *current, near-real-time* air quality — specifically AQI at a known geographic location, updated frequently throughout the day. AirNow publishes hourly files roughly 30–60 minutes after each observation hour, making it the right source for a near-real-time dashboard. For a production dashboard serving many users, downloading the hourly files into your own pipeline avoids hammering the AirNow API with repeated requests per user page load. The AirNow API is also a reasonable choice if the dashboard is low-traffic or prototype-stage, since it allows targeted queries by location without building a full pipeline. AQS bulk downloads would be wrong here — that data is QA/QC'd and arrives 6+ months late, making it useless for current conditions.

**b) An environmental justice advocate identifying neighborhoods with chronically poor or worsening air quality over the past decade:**

**Recommendation: AQS bulk downloads.**

This use case requires *historical, quality-assured data spanning many years*. AQS publishes annual bulk CSV downloads going back decades, with extensive QA/QC review that corrects errors, removes outliers, and flags data quality issues. For a multi-year trend analysis comparing neighborhoods or counties, this is the authoritative source. AirNow data is not retrospectively corrected — preliminary hourly readings may differ from the final QA'd values in AQS — so relying on AirNow for a decade-long trend study risks basing conclusions on uncorrected measurements. The AQS bulk downloads are also designed for exactly this kind of batch analysis: large CSVs organized by pollutant, geography, and year, built to be downloaded and processed in bulk.

**c) A school administrator who needs automated morning alerts when AQI exceeds a threshold:**

**Recommendation: AirNow API.**

An automated alert that fires each morning needs *current, targeted, low-latency* data for a specific location, and it needs to be triggerable on a schedule (e.g., a cron job at 7 AM). The AirNow API is the right fit: it supports queries by ZIP code, latitude/longitude, or monitoring site, and returns current AQI and forecast data in a machine-readable format. For a single-location morning check that runs once per day, the API's rate limits (10 requests/minute) are not a concern. Building a full file-download pipeline would be overkill for this use case — it would download hundreds of kilobytes of nationwide data just to extract one value. The AQS API would be wrong here for the same reason it was wrong in (b): the data is historical and not suitable for real-time alerting.
