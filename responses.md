# Assignment 03 Responses

## Part 4: BigQuery External Tables

### Hourly Observations — CSV External Table SQL

```sql
-- Paste your CREATE EXTERNAL TABLE statement here (use a wildcard URI)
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
```

### Hourly Observations — JSON-L External Table SQL

```sql
-- Paste your CREATE EXTERNAL TABLE statement here (use a wildcard URI)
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
```

### Hourly Observations — Parquet External Table SQL

```sql
-- Paste your CREATE EXTERNAL TABLE statement here (use a wildcard URI)
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_parquet`
OPTIONS (
    format = "PARQUET",
    uris = ["gs://musa5090-s26-hssherr-data/air_quality/hourly/*.parquet"]
);
```

### Site Locations — CSV External Table SQL

```sql
-- Paste your CREATE EXTERNAL TABLE statement here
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
```

### Site Locations — JSON-L External Table SQL

```sql
-- Paste your CREATE EXTERNAL TABLE statement here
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
```

### Site Locations — GeoParquet External Table SQL

```sql
-- Paste your CREATE EXTERNAL TABLE statement here
CREATE OR REPLACE EXTERNAL TABLE `air_quality.site_locations_geoparquet`
OPTIONS (
    format = "PARQUET",
    uris
    = ["gs://musa5090-s26-hssherr-data/air_quality/sites/site_locations.geoparquet"] -- noqa: L016
);
```

### Cross-Table Join Query

```sql
-- Paste your query that joins hourly observations with site locations here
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
```

---

## Part 5: Hive-Partitioned External Tables

### Hourly Observations — CSV (hive-partitioned)

```sql
-- Paste your CREATE EXTERNAL TABLE statement with hive partitioning options
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_csv_hive` (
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
WITH PARTITION COLUMNS
OPTIONS (
    format = "CSV",
    uris = ["gs://musa5090-s26-hssherr-data/air_quality/hourly/csv/*"],
    skip_leading_rows = 1,
    hive_partition_uri_prefix
    = "gs://musa5090-s26-hssherr-data/air_quality/hourly/csv/",
    require_hive_partition_filter = false
);
```

### Hourly Observations — JSON-L (hive-partitioned)

```sql
-- Paste your CREATE EXTERNAL TABLE statement with hive partitioning options
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_jsonl_hive` (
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
WITH PARTITION COLUMNS
OPTIONS (
    format = "JSON",
    uris = ["gs://musa5090-s26-hssherr-data/air_quality/hourly/jsonl/*"],
    hive_partition_uri_prefix
    = "gs://musa5090-s26-hssherr-data/air_quality/hourly/jsonl/",
    require_hive_partition_filter = false
);
```

### Hourly Observations — Parquet (hive-partitioned)

```sql
-- Paste your CREATE EXTERNAL TABLE statement with hive partitioning options
CREATE OR REPLACE EXTERNAL TABLE `air_quality.hourly_observations_parquet_hive`
WITH PARTITION COLUMNS
OPTIONS (
    format = "PARQUET",
    uris = ["gs://musa5090-s26-hssherr-data/air_quality/hourly/parquet/*"],
    hive_partition_uri_prefix
    = "gs://musa5090-s26-hssherr-data/air_quality/hourly/parquet/",
    require_hive_partition_filter = false
);
```

---

## Part 6: Analysis & Reflection

### 1. File Sizes

**Hourly data (single day):**

| Format  | File Size |
|---------|-----------|
| CSV     |    18MB   |
| JSON-L  |    43MB   |
| Parquet |    0.7MB  |

**Site locations:**

| Format     | File Size |
|------------|-----------|
| CSV        |    1MB    |
| JSON-L     |    0.5MB  |
| GeoParquet |    2.8MB  |

**Analysis:**
> [Your answer here — which is smallest/largest and why?]

For Hourly Data, JSON-L is largest followed by CSV and then Parquet. Parquet files are incredibly small in comparison to both of the other formats (3.9% of CSV size, 1.6% of JSON-L size), likely due to how its columnar format allows for far more efficient compression across larger datasets. Site locations, on the other hand, are inherently smaller files (from largest to smallest, parquet > CSV > JSON-L) with more columns and less rows compared to the hourly files, likely resulting in losing out on the compression benefits of parquet files.

### 2. Format Anatomy
> [Pick two formats and describe their structure. What are the key differences?]

CSV vs. JSON-L
- **CSV:** rowwise tabular format organized by rows, with commas separating each column's value and rows separated by newlines. As a text-based format, CSVs are a widely-adopted and compatible file format but are not necessarily the most efficient method for storing/querying large datasets.
- **JSON-L:** also a rowwise format where each line of data represents a complete JSON object (i.e. {"key1": "value1", "key2": "value2", etc.}). JSON-L is easier to parse since each row/line can be processed independently and doesn't require loading the entire file into memory as with a normal JSON format. However, this method can still be more storage-intensive than CSV's for large datasets since there is inherently more characters utilized across the entire file.

### 3. Choosing Formats for BigQuery
> [Why is Parquet preferred over CSV or JSON-L? Consider performance and cost.]

Parquet is a columnar file format that allows for more efficient querying if selecting only a subset of columns from a dataset. This alone makes Parquet files more ideal for the storage/transfer of queryable data to/from cloud storage services, but Parquet files also are typically easier to compress since data of the same type are all stored together and column schemas are often stored as metadata for easy data type recognition by a wide variety of software/cloud services.

### 4. Pipeline vs. Warehouse Joins

> [You kept hourly data and site locations as separate tables and joined them in BigQuery. What if you had joined them during the prepare step instead (denormalization)? What are the trade-offs of each approach?]

Joining the tables in the prepare step requires operating on both datasets utilizing local resources (memory & storage), which can vary in their effectiveness if not sufficient to hold enough/all of the data in memory. There are performance benefits that come from operating on data in BigQuery instead of with Python or JavaScript, as the former has been heavily optimized for performing data queries and transformations on structural datasets.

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

**a) A parent who wants a dashboard showing current air quality near their child's school:** <br>
I'd recommend the AirNow API for this use case. A dashboard displaying current air quality requires more frequent data acquisition than is possible with the AirNow hourly files, while the AQS API does not provide real-time data. It would be best to set up a pipeline that calls the AirNow API every few minutes or so to get the most accurate data and send it to a cloud service processing and display on the dashboard.

**b) An environmental justice advocate identifying neighborhoods with chronically poor air quality over the past decade:** <br>
If the person simply requires a significant amount of historical data and doesn't need to continuously incorporate current data, AQS bulk downloads would be most suitable. AQS files have far more detail than those available in AirNow (typically only criteria pollutant concentrations are posted by the latter). There is also no need to set up a cloud-based method of processing this data, since simply downloading these files once to process them locally or in a local database would suffice for a one-time analysis.

**c) A school administrator who needs automated morning alerts when AQI exceeds a threshold:** <br>
I would utilized the AirNow hourly files for this use case. Unlike the dashboard example, the administrator only needs alerts once per day, which can be satisfied by pulling a single hour's file of data every morning and uploading/transforming/processing it within a cloud service in order to flag any instances of thresholds being exceeded.  
