# Assignment 03 Responses

## Part 4: BigQuery External Tables

### Hourly Observations — CSV External Table SQL

```sql
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_csv` (
    valid_date STRING,
    valid_time STRING,
    aqsid STRING,
    site_name STRING,
    gmt_offset FLOAT64,
    parameter_name STRING,
    reporting_units STRING,
    value FLOAT64,
    data_source STRING
)
OPTIONS (
    format = 'CSV',
    uris = ['gs://assignment3-jasonfan-data/air_quality/hourly/2024-*.csv'],
    skip_leading_rows = 1
);
```

### Hourly Observations — JSON-L External Table SQL

```sql
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_jsonl` (
    valid_date STRING,
    valid_time STRING,
    aqsid STRING,
    site_name STRING,
    gmt_offset FLOAT64,
    parameter_name STRING,
    reporting_units STRING,
    value FLOAT64,
    data_source STRING
)
OPTIONS (
    format = 'JSON',
    uris = ['gs://assignment3-jasonfan-data/air_quality/hourly/2024-*.jsonl']
);
```

### Hourly Observations — Parquet External Table SQL

```sql
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_parquet`
OPTIONS (
    format = 'PARQUET',
    uris = ['gs://assignment3-jasonfan-data/air_quality/hourly/2024-*.parquet']
);
```

### Site Locations — CSV External Table SQL

```sql
CREATE OR REPLACE EXTERNAL TABLE `air_quality.site_locations_csv`
OPTIONS (
    format = 'CSV',
    uris = ['gs://assignment3-jasonfan-data/air_quality/sites/site_locations.csv'],
    skip_leading_rows = 1
);
```

### Site Locations — JSON-L External Table SQL

```sql
CREATE OR REPLACE EXTERNAL TABLE `air_quality.site_locations_jsonl`
OPTIONS (
    format = 'JSON',
    uris = ['gs://assignment3-jasonfan-data/air_quality/sites/site_locations.jsonl']
);
```

### Site Locations — GeoParquet External Table SQL

```sql
CREATE OR REPLACE EXTERNAL TABLE `air_quality.site_locations_geoparquet`
OPTIONS (
    format = 'PARQUET',
    uris = ['gs://assignment3-jasonfan-data/air_quality/sites/site_locations.geoparquet']
);
```

### Cross-Table Join Query

```sql
-- Average PM2.5 by US state for 2024-07-15
SELECT
    s.StateAbbreviation AS state,
    AVG(SAFE_CAST(h.value AS FLOAT64)) AS avg_pm25,
    COUNT(*) AS n_observations
FROM `air_quality.hourly_observations_parquet` AS h
JOIN `air_quality.site_locations_csv` AS s
    ON h.aqsid = s.AQSID
WHERE h.parameter_name = 'PM2.5'
    AND h.valid_date = '07/15/24'
    AND s.CountryFIPS = 'US'
    AND h.value IS NOT NULL
GROUP BY state
ORDER BY avg_pm25 DESC;
```

---

## Part 5: Hive-Partitioned External Tables

### Hourly Observations — CSV (hive-partitioned)

```sql
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_csv_hive` (
    valid_date STRING,
    valid_time STRING,
    aqsid STRING,
    site_name STRING,
    gmt_offset FLOAT64,
    parameter_name STRING,
    reporting_units STRING,
    value FLOAT64,
    data_source STRING
)
WITH PARTITION COLUMNS
OPTIONS (
    format = 'CSV',
    uris = ['gs://assignment3-jasonfan-data/air_quality/hourly/csv/*'],
    hive_partition_uri_prefix = 'gs://assignment3-jasonfan-data/air_quality/hourly/csv',
    require_hive_partition_filter = false,
    skip_leading_rows = 1
);
```

### Hourly Observations — JSON-L (hive-partitioned)

```sql
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_jsonl_hive` (
    valid_date STRING,
    valid_time STRING,
    aqsid STRING,
    site_name STRING,
    gmt_offset FLOAT64,
    parameter_name STRING,
    reporting_units STRING,
    value FLOAT64,
    data_source STRING
)
WITH PARTITION COLUMNS
OPTIONS (
    format = 'JSON',
    uris = ['gs://assignment3-jasonfan-data/air_quality/hourly/jsonl/*'],
    hive_partition_uri_prefix = 'gs://assignment3-jasonfan-data/air_quality/hourly/jsonl',
    require_hive_partition_filter = false
);
```

### Hourly Observations — Parquet (hive-partitioned)

```sql
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_parquet_hive`
WITH PARTITION COLUMNS
OPTIONS (
    format = 'PARQUET',
    uris = ['gs://assignment3-jasonfan-data/air_quality/hourly/parquet/*'],
    hive_partition_uri_prefix = 'gs://assignment3-jasonfan-data/air_quality/hourly/parquet',
    require_hive_partition_filter = false
);
```

---

## Part 6: Analysis & Reflection

### 1. File Sizes

**Hourly data (single day, 2024-07-01):**

| Format  | File Size  |
|---------|------------|
| CSV     | 17.60 MB   |
| JSON-L  | 41.67 MB   |
| Parquet | 0.78 MB    |

**Site locations:**

| Format     | File Size  |
|------------|------------|
| CSV        | 1008.7 KB  |
| JSON-L     | 2867.1 KB  |
| GeoParquet | 474.9 KB   |

**Analysis:**
> Across both datasets, **Parquet/GeoParquet are the smallest** and **JSON-L is the largest**. JSON-L repeats every column name on every row and stores all values as text, which inflates the file substantially. CSV is more compact than JSON-L because it puts column names only in the header, but every value is still serialized as text and there is no compression. Parquet stores data in a columnar binary layout with per-column type information and compression (Snappy by default), so repeated values like `parameter_name='PM2.5'` and `reporting_units='UG/M3'` collapse efficiently and numeric columns are stored in their native binary form rather than as decimal strings. GeoParquet adds a binary WKB geometry column but is still much smaller than the text formats for the same reason.

### 2. Format Anatomy

> **CSV** is a row-oriented plain-text format. Each line is a record, fields are separated by a delimiter (usually a comma), and an optional header row names the columns. Everything is text — there is no schema and no type information, so a downstream reader has to infer or be told that `12.3` is a number and `2024-07-01` is a date. Reading any one column requires scanning every byte of every row.
>
> **Parquet** is a column-oriented binary format. The file is divided into row groups, and inside each row group the values for each column are stored contiguously as a typed column chunk with its own encoding and compression (e.g. dictionary encoding for low-cardinality strings, RLE, Snappy). A footer at the end of the file holds the schema, row-group offsets, and per-column min/max statistics. A reader that only needs three columns out of nine can seek directly to those column chunks and skip the rest, and the statistics let it skip whole row groups that don't match a filter. The trade-off: Parquet is not human-readable and requires a library to write or inspect.

### 3. Choosing Formats for BigQuery

> Parquet is preferred for BigQuery external tables for both performance and cost reasons.
>
> **Performance.** BigQuery external queries on CSV or JSON-L have to read and parse the entire file for every query, even when the query selects only a few columns. Parquet's columnar layout lets BigQuery read just the column chunks it needs, and its row-group min/max statistics let it skip ranges of rows that can't satisfy a `WHERE` clause. Types are also embedded in the file, so there is no parse-and-cast step on every read.
>
> **Cost.** External-table queries are billed by bytes scanned. Because Parquet files are smaller (compression + binary encoding) and BigQuery only has to scan the relevant columns and row groups, the effective bytes scanned per query are dramatically lower than with CSV/JSON-L. Smaller files also cost less to store in GCS and less in egress when read. JSON-L is the worst of both worlds for analytics: largest files, slowest parse, no projection pushdown.

### 4. Pipeline vs. Warehouse Joins

> **Joining at query time (the Part 4 approach)** keeps the two datasets normalized. The hourly file just stores the `aqsid`, and the join to site metadata happens inside BigQuery whenever you need coordinates or state. This keeps storage small and means you can update site metadata in one place — fix a typo in `SiteName` and every historical observation reflects it. The downside is that every analytical query pays the cost of a JOIN, and consumers of the data need to know how to write that join correctly.
>
> **Joining at prepare time (the Part 6 approach)** denormalizes — every observation row carries lat/lon/state/county along with it. Queries are simpler (no JOIN), faster (especially on Parquet, where the extra columns are still cheap to skip when not selected), and the files are self-contained, which makes them easier for downstream tools (a GeoParquet of pre-joined observations drops straight into a GIS without any join logic). The costs are bigger files, duplicated metadata across every row, and a "frozen" snapshot of site metadata — if a site is later corrected or relocated, you have to re-run the backfill to pick up the change.
>
> **When to pick which:** prefer the warehouse join when site metadata changes meaningfully over time, when storage is at a premium, or when the analyst audience is comfortable with SQL. Prefer the pre-joined output when the data will be consumed by tools that don't speak join (mapping libraries, lightweight dashboards), when read latency matters more than storage, or when you want to ship a single self-contained artifact (e.g. a daily GeoParquet) downstream.

#### Stretch Challenge (optional)

```sql
-- Merged Hourly + Sites — CSV (hive-partitioned)
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_with_sites_csv`
WITH PARTITION COLUMNS
OPTIONS (
    format = 'CSV',
    uris = ['gs://assignment3-jasonfan-data/air_quality/hourly_with_sites/csv/*'],
    hive_partition_uri_prefix = 'gs://assignment3-jasonfan-data/air_quality/hourly_with_sites/csv',
    require_hive_partition_filter = false,
    skip_leading_rows = 1
);
```

```sql
-- Merged Hourly + Sites — JSON-L (hive-partitioned)
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_with_sites_jsonl`
WITH PARTITION COLUMNS
OPTIONS (
    format = 'JSON',
    uris = ['gs://assignment3-jasonfan-data/air_quality/hourly_with_sites/jsonl/*'],
    hive_partition_uri_prefix = 'gs://assignment3-jasonfan-data/air_quality/hourly_with_sites/jsonl',
    require_hive_partition_filter = false
);
```

```sql
-- Merged Hourly + Sites — GeoParquet (hive-partitioned)
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_with_sites_geoparquet`
WITH PARTITION COLUMNS
OPTIONS (
    format = 'PARQUET',
    uris = ['gs://assignment3-jasonfan-data/air_quality/hourly_with_sites/geoparquet/*'],
    hive_partition_uri_prefix = 'gs://assignment3-jasonfan-data/air_quality/hourly_with_sites/geoparquet',
    require_hive_partition_filter = false
);
```

### 5. Choosing a Data Source

For each person below, which air quality data source (AirNow hourly files, AirNow API, AQS bulk downloads, or AQS API) would you recommend, and why?

**a) A parent who wants a dashboard showing current air quality near their child's school:**
> **AirNow hourly files**, ingested into a small cloud pipeline that powers the dashboard. The parent's decision ("can my kid play outside today?") is a recurring, near-real-time question — AQS is too delayed (6+ months QA lag), and the AirNow API is rate-limited and not designed to serve every page load. By downloading the hourly files into your own bucket and warehouse, the dashboard can be re-loaded by many users without ever hitting EPA's infrastructure, and the most recent reading near the school is always there.

**b) An environmental justice advocate identifying neighborhoods with chronically poor air quality over the past decade:**
> **AQS bulk downloads.** This is exactly the use case AQS is designed for: long-horizon, quality-assured historical data with full QA/QC. AirNow's near-real-time data isn't validated and only goes back as far as the rolling archive. For decade-scale trend analysis you want the canonical record, and you want it as bulk files so you can run aggregations across millions of rows without bumping into the AQS API's rate limits or its same-calendar-year date restriction.

**c) A school administrator who needs automated morning alerts when AQI exceeds a threshold:**
> **AirNow API** (or AirNow hourly files if the school's stack already has a pipeline). The decision is recurring but low-volume — one check per school each morning — so a small number of targeted API calls fits well within AirNow's intended use. The API gives the most current observation for a specific location without the overhead of standing up a pipeline. If many schools across a district need the same alert, it's worth promoting to the file-based pipeline so the district isn't fanning out hundreds of API calls every morning.
