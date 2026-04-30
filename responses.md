# Assignment 03 Responses

> Bucket name used throughout: `musa5090-s26-zhanchaoyang-data`. All SQL is also kept in `scripts/04_create_tables.sql`, `scripts/05_create_tables.sql`, and `scripts/06_create_tables.sql`.

## Part 4: BigQuery External Tables

### Hourly Observations — CSV External Table SQL

```sql
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_csv`
OPTIONS (
  format = 'CSV',
  uris = ['gs://musa5090-s26-zhanchaoyang-data/air_quality/hourly/*.csv'],
  skip_leading_rows = 1
);
```

### Hourly Observations — JSON-L External Table SQL

```sql
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_jsonl`
OPTIONS (
  format = 'JSON',
  uris = ['gs://musa5090-s26-zhanchaoyang-data/air_quality/hourly/*.jsonl']
);
```

### Hourly Observations — Parquet External Table SQL

```sql
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_parquet`
OPTIONS (
  format = 'PARQUET',
  uris = ['gs://musa5090-s26-zhanchaoyang-data/air_quality/hourly/*.parquet']
);
```

### Site Locations — CSV External Table SQL

```sql
CREATE OR REPLACE EXTERNAL TABLE `air_quality.site_locations_csv`
OPTIONS (
  format = 'CSV',
  uris = ['gs://musa5090-s26-zhanchaoyang-data/air_quality/sites/site_locations.csv'],
  skip_leading_rows = 1
);
```

### Site Locations — JSON-L External Table SQL

```sql
CREATE OR REPLACE EXTERNAL TABLE `air_quality.site_locations_jsonl`
OPTIONS (
  format = 'JSON',
  uris = ['gs://musa5090-s26-zhanchaoyang-data/air_quality/sites/site_locations.jsonl']
);
```

### Site Locations — GeoParquet External Table SQL

```sql
CREATE OR REPLACE EXTERNAL TABLE `air_quality.site_locations_geoparquet`
OPTIONS (
  format = 'PARQUET',
  uris = ['gs://musa5090-s26-zhanchaoyang-data/air_quality/sites/site_locations.geoparquet']
);
```

### Cross-Table Join Query

Average PM2.5 by state on 2024-07-15, joining the hourly observations to site locations to bring in the state column:

```sql
SELECT
  s.StateAbbreviation AS state,
  COUNT(*)            AS observation_count,
  AVG(SAFE_CAST(h.value AS FLOAT64)) AS avg_pm25
FROM `air_quality.hourly_observations_parquet` AS h
JOIN `air_quality.site_locations_geoparquet`   AS s
  ON h.aqsid = s.AQSID
WHERE h.parameter_name = 'PM2.5'
  AND h.valid_date     = '07/15/24'
  AND s.CountryFIPS    = 'US'
GROUP BY state
ORDER BY avg_pm25 DESC;
```

---

## Part 5: Hive-Partitioned External Tables

### Hourly Observations — CSV (hive-partitioned)

```sql
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_csv_hive`
WITH PARTITION COLUMNS (airnow_date DATE)
OPTIONS (
  format = 'CSV',
  uris = ['gs://musa5090-s26-zhanchaoyang-data/air_quality/hourly/csv/*'],
  hive_partition_uri_prefix = 'gs://musa5090-s26-zhanchaoyang-data/air_quality/hourly/csv',
  require_hive_partition_filter = false,
  skip_leading_rows = 1
);
```

### Hourly Observations — JSON-L (hive-partitioned)

```sql
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_jsonl_hive`
WITH PARTITION COLUMNS (airnow_date DATE)
OPTIONS (
  format = 'JSON',
  uris = ['gs://musa5090-s26-zhanchaoyang-data/air_quality/hourly/jsonl/*'],
  hive_partition_uri_prefix = 'gs://musa5090-s26-zhanchaoyang-data/air_quality/hourly/jsonl',
  require_hive_partition_filter = false
);
```

### Hourly Observations — Parquet (hive-partitioned)

```sql
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_parquet_hive`
WITH PARTITION COLUMNS (airnow_date DATE)
OPTIONS (
  format = 'PARQUET',
  uris = ['gs://musa5090-s26-zhanchaoyang-data/air_quality/hourly/parquet/*'],
  hive_partition_uri_prefix = 'gs://musa5090-s26-zhanchaoyang-data/air_quality/hourly/parquet',
  require_hive_partition_filter = false
);
```

---

## Part 6: Analysis & Reflection

### 1. File Sizes

Sizes for the prepared output files (single day = 2024-07-01):

**Hourly data (single day):**

| Format  | File Size | Bytes      |
|---------|-----------|------------|
| CSV     | 17.4 MB   | 18,266,439 |
| JSON-L  | 41.7 MB   | 43,697,684 |
| Parquet | 640 KB    | 655,352    |

**Site locations:**

| Format     | File Size | Bytes     |
|------------|-----------|-----------|
| CSV        | 1.0 MB    | 1,025,453 |
| JSON-L     | 2.8 MB    | 2,944,561 |
| GeoParquet | 476 KB    | 486,922   |

**Analysis.** Parquet is by far the smallest — for the hourly file it is roughly 28× smaller than CSV and 67× smaller than JSON-L. JSON-L is the largest because it repeats every column name on every row and stores everything as a UTF-8 string. CSV is in the middle: it does not repeat column names, but values are still text and there is no compression. Parquet is small because it is a binary, columnar format with compression (Snappy here): each column is stored together with a single physical type, runs of repeated values (parameter names, units, source codes) compress well, and there is no per-row schema overhead.

### 2. Format Anatomy

**CSV.** Plain text, row-oriented, one record per line, fields separated by a delimiter (here `|` in the raw files, `,` after prepare). It carries no schema — the reader has to be told the column names and types out of band. To read a single column you still have to scan every byte of the file. There is no built-in compression. It is the lowest-common-denominator format: any tool can open it, but it is fragile around quoting, encoding, and embedded delimiters.

**Parquet.** Binary, columnar, schema-on-disk. The file is split into row groups; each row group stores each column as a contiguous block (a "column chunk") with its own encoding (dictionary, RLE, delta, …) and compression codec (Snappy, ZSTD, …). A footer at the end of the file holds the schema and per-column statistics (min/max, null count) for every row group. This lets a reader (like BigQuery) skip directly to the columns it needs and prune entire row groups using the statistics, reading only a small fraction of the file. The trade-off is that Parquet is opaque without tooling — you cannot eyeball it the way you can a CSV.

### 3. Choosing Formats for BigQuery

Parquet is preferred over CSV / JSON-L for two reinforcing reasons:

- **Performance.** External-table queries are billed and bounded by *bytes scanned*. Because Parquet is columnar, BigQuery only reads the columns referenced by the query; CSV and JSON-L force a full row scan even if you `SELECT` one field. Parquet's row-group statistics let BigQuery skip whole chunks that cannot match a `WHERE` predicate. CSV/JSON-L also have to be parsed (delimiters, quotes, escapes, JSON tokens) every time a query runs, while Parquet decodes a typed binary stream.
- **Cost.** GCS storage is priced per byte and BigQuery on-demand pricing is per byte scanned. Parquet's compression and columnar layout cut both. For our 2024-07-01 hourly data the same logical rows take 640 KB as Parquet versus 18 MB as CSV — a ~28× drop in storage and, for a column-projecting query, an even larger drop in scanned bytes.

### 4. Pipeline vs. Warehouse Joins

Joining at query time (the Part 4 approach) keeps the pipeline simple and the data normalized: the hourly file stays small, site metadata lives in one place, and if a site's name or coordinates are ever corrected you fix one row in the sites table and every historical observation suddenly reads the corrected value. The cost is that every analytic query has to pay for a join, and any consumer who only has access to the hourly file does not have lat/lon.

Joining during prepare (the Part 6 stretch) produces a denormalized, self-contained file: every observation row carries lat/lon, state, county, etc., so dashboards, GIS tools, and BigQuery queries can all read the same single source without a join. Queries are cheaper and simpler. The downside is that the file is much larger (the merged 2024-07-01 CSV is ~35 MB vs 17.4 MB), and the values are *frozen at prepare time* — if a site's metadata changes you have to backfill every partition that referenced it.

Use a warehouse join when site metadata is volatile, when storage matters more than per-query latency, or when you have multiple downstream tables that all need the same site fields. Use a prepare-time join when the data leaves the warehouse (GIS tools, parquet downloads, dashboards), when site metadata is stable, or when you want predictable single-table reads at query time.

#### Stretch Challenge

The stretch implementation lives in `scripts/06_prepare.py`, `scripts/06_upload_to_gcs.py`, and `scripts/06_create_tables.sql`.

```sql
-- Merged Hourly + Sites — CSV (hive-partitioned)
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_with_sites_csv`
WITH PARTITION COLUMNS (airnow_date DATE)
OPTIONS (
  format = 'CSV',
  uris = ['gs://musa5090-s26-zhanchaoyang-data/air_quality/hourly_with_sites/csv/*'],
  hive_partition_uri_prefix = 'gs://musa5090-s26-zhanchaoyang-data/air_quality/hourly_with_sites/csv',
  require_hive_partition_filter = false,
  skip_leading_rows = 1
);
```

```sql
-- Merged Hourly + Sites — JSON-L (hive-partitioned)
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_with_sites_jsonl`
WITH PARTITION COLUMNS (airnow_date DATE)
OPTIONS (
  format = 'JSON',
  uris = ['gs://musa5090-s26-zhanchaoyang-data/air_quality/hourly_with_sites/jsonl/*'],
  hive_partition_uri_prefix = 'gs://musa5090-s26-zhanchaoyang-data/air_quality/hourly_with_sites/jsonl',
  require_hive_partition_filter = false
);
```

```sql
-- Merged Hourly + Sites — GeoParquet (hive-partitioned)
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_with_sites_geoparquet`
WITH PARTITION COLUMNS (airnow_date DATE)
OPTIONS (
  format = 'PARQUET',
  uris = ['gs://musa5090-s26-zhanchaoyang-data/air_quality/hourly_with_sites/geoparquet/*'],
  hive_partition_uri_prefix = 'gs://musa5090-s26-zhanchaoyang-data/air_quality/hourly_with_sites/geoparquet',
  require_hive_partition_filter = false
);
```

### 5. Choosing a Data Source

**a) A parent who wants a dashboard showing current air quality near their child's school.**
Use the **AirNow API**. The parent cares about *now*, and the API exposes the latest hourly observation by lat/lon or zip with a small JSON payload that fits a dashboard. Pulling the bulk hourly files would mean re-downloading hundreds of unrelated rows every hour and parsing pipe-delimited text in the browser; the AQS sources only publish data after a long QA delay (typically months), which makes them the wrong tool for "current."

**b) An environmental justice advocate identifying neighborhoods with chronically poor or worsening air quality over the past decade.**
Use **AQS bulk downloads**. AQS is the EPA's official, fully QA'd archive — exactly what you want when you are making claims about long-term trends and exposure disparities. AirNow is preliminary (real-time) data and is not the right basis for a decade-long historical analysis. Bulk downloads also avoid the rate limits and pagination of the AQS API when you are pulling years of data across many monitors.

**c) A school administrator who needs automated morning alerts when AQI exceeds a threshold.**
Use the **AirNow API**, hit once each morning for the school's location and trigger an alert when the returned AQI clears the threshold. The administrator only needs the latest reading for one site, which makes the API the cheapest, simplest fit; the bulk hourly files would be overkill (~700 KB per hour for the whole continent), and AQS is too delayed to drive a same-morning alert.
