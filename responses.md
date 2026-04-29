# Assignment 03 Responses

## Part 4: BigQuery External Tables

### Hourly Observations — CSV External Table SQL

```sql
-- Paste your CREATE EXTERNAL TABLE statement here (use a wildcard URI)
CREATE OR REPLACE EXTERNAL TABLE air_quality.hourly_observations_csv
OPTIONS (
    format = 'CSV',
    uris = ['gs://musa5090-s26-sidneyjeffries-data/air_quality/hourly/*.csv'],
    skip_leading_rows = 1
);
```

### Hourly Observations — JSON-L External Table SQL

```sql
-- Paste your CREATE EXTERNAL TABLE statement here (use a wildcard URI)
CREATE OR REPLACE EXTERNAL TABLE air_quality.hourly_observations_jsonl
OPTIONS (
    format = 'NEWLINE_DELIMITED_JSON',
    uris = ['gs://musa5090-s26-sidneyjeffries-data/air_quality/hourly/*.jsonl']
);
```

### Hourly Observations — Parquet External Table SQL

```sql
-- Paste your CREATE EXTERNAL TABLE statement here (use a wildcard URI)
CREATE OR REPLACE EXTERNAL TABLE air_quality.hourly_observations_parquet
OPTIONS (
    format = 'PARQUET',
    uris = ['gs://musa5090-s26-sidneyjeffries-data/air_quality/hourly/*.parquet']
);
```

### Site Locations — CSV External Table SQL

```sql
-- Paste your CREATE EXTERNAL TABLE statement here
CREATE OR REPLACE EXTERNAL TABLE air_quality.site_locations_csv
OPTIONS (
    format = 'CSV',
    uris = ['gs://musa5090-s26-sidneyjeffries-data/air_quality/sites/site_locations.csv'],
    skip_leading_rows = 1
);
```

### Site Locations — JSON-L External Table SQL

```sql
-- Paste your CREATE EXTERNAL TABLE statement here
CREATE OR REPLACE EXTERNAL TABLE air_quality.site_locations_jsonl
OPTIONS (
    format = 'NEWLINE_DELIMITED_JSON',
    uris = ['gs://musa5090-s26-sidneyjeffries-data/air_quality/sites/site_locations.jsonl']
);
```

### Site Locations — GeoParquet External Table SQL

```sql
-- Paste your CREATE EXTERNAL TABLE statement here
CREATE OR REPLACE EXTERNAL TABLE air_quality.site_locations_geoparquet
OPTIONS (
    format = 'PARQUET',
    uris = ['gs://musa5090-s26-sidneyjeffries-data/air_quality/sites/site_locations.geoparquet']
);
```

### Cross-Table Join Query

```sql
-- Paste your query that joins hourly observations with site locations here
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
```

---

## Part 5: Hive-Partitioned External Tables

### Hourly Observations — CSV (hive-partitioned)

```sql
-- Paste your CREATE EXTERNAL TABLE statement with hive partitioning options
CREATE OR REPLACE EXTERNAL TABLE air_quality.hourly_observations_hive_csv
WITH PARTITION COLUMNS (airnow_date DATE)
OPTIONS (
    format = 'CSV',
    uris = ['gs://musa5090-s26-sidneyjeffries-data/air_quality/hourly/csv/*'],
    skip_leading_rows = 1,
    hive_partition_uri_prefix = 'gs://musa5090-s26-sidneyjeffries-data/air_quality/hourly/csv'
);
```

### Hourly Observations — JSON-L (hive-partitioned)

```sql
-- Paste your CREATE EXTERNAL TABLE statement with hive partitioning options
CREATE OR REPLACE EXTERNAL TABLE air_quality.hourly_observations_hive_jsonl
WITH PARTITION COLUMNS (airnow_date DATE)
OPTIONS (
    format = 'NEWLINE_DELIMITED_JSON',
    uris = ['gs://musa5090-s26-sidneyjeffries-data/air_quality/hourly/jsonl/*'],
    hive_partition_uri_prefix = 'gs://musa5090-s26-sidneyjeffries-data/air_quality/hourly/jsonl'
);
```

### Hourly Observations — Parquet (hive-partitioned)

```sql
-- Paste your CREATE EXTERNAL TABLE statement with hive partitioning options
CREATE OR REPLACE EXTERNAL TABLE air_quality.hourly_observations_hive_parquet
WITH PARTITION COLUMNS (airnow_date DATE)
OPTIONS (
    format = 'PARQUET',
    uris = ['gs://musa5090-s26-sidneyjeffries-data/air_quality/hourly/parquet/*'],
    hive_partition_uri_prefix = 'gs://musa5090-s26-sidneyjeffries-data/air_quality/hourly/parquet'
);
```

---

## Part 6: Analysis & Reflection

### 1. File Sizes

**Hourly data (single day):**

| Format  | File Size |
|---------|-----------|
| CSV     | 18.5 MB   |
| JSON-L  | 43.7 MB   |
| Parquet | 815 KB    |

**Site locations:**

| Format     | File Size |
|------------|-----------|
| CSV        | 1 MB      |
| JSON-L     | 3 MB      |
| GeoParquet | 485.8 KB  |

**Analysis:**
The largest of the three files for both the Hourly dataset and the Site Locations was the JSON-L file at 43.7 MB and 3 MB.
The Parquet and GeoParquet were the smallest file sizes at 815 KB and 485.8 KB respectively. Parquet and 
GeoParquet have the lowest file sizes of the three provided is because it is column-based and compressed, while JSON-L repeats
every column name on a single row.

### 2. Format Anatomy

CSV, or Comma separated values is a plain text format while Parquet is a binary columnar format.
CSV files store each value as a string and are known to be human-readable through various software. 
While still fairly small, the data is not as compressed as Parquet files. Parquet files stores all 
values from the same column together.It compresses identical values using a mix of a dictionary of encoding 
and run-length encoding to compress repeating values efficentially. However, Parquet files need a python 
library to open them and are not human-readable like CSV files. 


### 3. Choosing Formats for BigQuery

> [Why is Parquet preferred over CSV or JSON-L? Consider performance and cost.]
Parquet is preferred in comparison to file types like JSON-L and CSV because of its compressed file size. Because 
this is the most compressed, and utilizes the least amount of columns, BigQuery charges less when analyzing the 
data for a query. CSV and JSON-L are row-based which forces BigQuery to look at every row for its performance. 
This also makes it more expensive to use CSV and JSON-L in comparison to Parquet. 

### 4. Pipeline vs. Warehouse Joins

> [You kept hourly data and site locations as separate tables and joined them in BigQuery. What if you had joined them during the prepare step instead (denormalization)? What are the trade-offs of each approach?]

By joining the tables in the prepare.py, the queries are a lot easier and faster to run. However, 
the drawback is if that if the site data changes, then the prepare step will have to run again.

If the data is joined in BigQuery, then you are paying for the join everytime its ran. 
The data being in separate tables within Bigquery is helpful for flexibility in case
something is wrong prior to the join.  

#### Stretch Challenge (optional)

If you implemented the stretch challenge (scripts `06_prepare`, `06_upload_to_gcs`, `06_create_tables.sql`), paste your SQL statements here:

```sql
-- Merged Hourly + Sites — CSV (hive-partitioned)
CREATE OR REPLACE EXTERNAL TABLE air_quality.hourly_with_sites_csv
WITH PARTITION COLUMNS (airnow_date DATE)
OPTIONS (
    format = 'CSV',
    uris = ['gs://musa5090-s26-sidneyjeffries-data/air_quality/hourly_with_sites/csv/*'],
    skip_leading_rows = 1,
    hive_partition_uri_prefix = 'gs://musa5090-s26-sidneyjeffries-data/air_quality/hourly_with_sites/csv'
);
```

```sql
-- Merged Hourly + Sites — JSON-L (hive-partitioned)
CREATE OR REPLACE EXTERNAL TABLE air_quality.hourly_with_sites_jsonl
WITH PARTITION COLUMNS (airnow_date DATE)
OPTIONS (
    format = 'NEWLINE_DELIMITED_JSON',
    uris = ['gs://musa5090-s26-sidneyjeffries-data/air_quality/hourly_with_sites/jsonl/*'],
    hive_partition_uri_prefix = 'gs://musa5090-s26-sidneyjeffries-data/air_quality/hourly_with_sites/jsonl'
);
```

```sql
-- Merged Hourly + Sites — GeoParquet (hive-partitioned)
CREATE OR REPLACE EXTERNAL TABLE air_quality.hourly_with_sites_geoparquet
WITH PARTITION COLUMNS (airnow_date DATE)
OPTIONS (
    format = 'PARQUET',
    uris = ['gs://musa5090-s26-sidneyjeffries-data/air_quality/hourly_with_sites/geoparquet/*'],
    hive_partition_uri_prefix = 'gs://musa5090-s26-sidneyjeffries-data/air_quality/hourly_with_sites/geoparquet'
);
```

### 5. Choosing a Data Source

For each person below, which air quality data source (AirNow hourly files, AirNow API, AQS bulk downloads, or AQS API) would you recommend, and why?

**a) A parent who wants a dashboard showing current air quality near their child's school:**
> [Your answer here]

   A parent who wants to know about the current ir quality near their child's school should use the
   AirNow hourly files datasource. The hourly files has the most up to date information, which is the main 
   need for the parent. 

**b) An environmental justice advocate identifying neighborhoods with chronically poor air quality over the past decade:**
> [Your answer here]
   An environmental justice advocate looking at poor air quality for neighborhoods should look at the 
   Air Quality System's bulk downloads. The AQS stores historical data which can help determine longtime patterns with neighborhoods 
   of poor air quality. 

**c) A school administrator who needs automated morning alerts when AQI exceeds a threshold:**
> [Your answer here]
  The best data source for a school administrator who needs autmated alerts would be Airnow API.
  This API is the best choice since it can be queried on a schedule regularly every morning. 