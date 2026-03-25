# Assignment 03 Responses

## Part 4: BigQuery External Tables

### Hourly Observations — CSV External Table SQL

```sql
CREATE OR REPLACE EXTERNAL TABLE data_lake.hourly_observations_csv (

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
  uris = ['gs://marqusee-musa-assignment-3-data/air_quality/hourly/*.csv']);
```

### Hourly Observations — JSON-L External Table SQL

```sql
CREATE OR REPLACE EXTERNAL TABLE data_lake.hourly_observations_jsonl (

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
  uris = ['gs://marqusee-musa-assignment-3-data/air_quality/hourly/*.jsonl']);
```

### Hourly Observations — Parquet External Table SQL

```sql
CREATE OR REPLACE EXTERNAL TABLE data_lake.hourly_observations_parquet
OPTIONS (
  format = 'PARQUET',
  uris = ['gs://marqusee-musa-assignment-3-data/air_quality/hourly/*.parquet']
)
```

### Site Locations — CSV External Table SQL

```sql
CREATE OR REPLACE EXTERNAL TABLE data_lake.site_locations_csv (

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
  uris = ['gs://marqusee-musa-assignment-3-data/air_quality/sites/site_locations.csv']);
```
```

### Site Locations — JSON-L External Table SQL

```sql
CREATE OR REPLACE EXTERNAL TABLE data_lake.site_locations_jsonl (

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
  uris = ['gs://marqusee-musa-assignment-3-data/air_quality/sites/site_locations.jsonl']);
```

### Site Locations — GeoParquet External Table SQL

```sql
CREATE OR REPLACE EXTERNAL TABLE data_lake.sites_geoparquet
OPTIONS (
  format = 'PARQUET',
  uris = ['gs://marqusee-musa-assignment-3-data/air_quality/sites/site_locations.geoparquet']
)
```

### Cross-Table Join Query

```sql
SELECT h.*,
    s.latitude,
    s.longitude
FROM data_lake.hourly_observations_csv AS h
JOIN data_lake.site_locations_csv AS s
    ON h.aqsid = s.aqsid;
```

---

## Part 5: Hive-Partitioned External Tables

### Hourly Observations — CSV (hive-partitioned)

```sql
CREATE OR REPLACE EXTERNAL TABLE data_lake.hourly_observations_csv_partitioned
WITH PARTITION COLUMNS (
  airnow_date DATE
)
OPTIONS (
  format = 'CSV',
  uris = ['gs://marqusee-musa-assignment-3-data/air_quality/hourly/csv/*'],
  hive_partition_uri_prefix = 'gs://marqusee-musa-assignment-3-data/air_quality/hourly/csv'
)
```

### Hourly Observations — JSON-L (hive-partitioned)

```sql
CREATE OR REPLACE EXTERNAL TABLE data_lake.hourly_observations_csv_partitioned
WITH PARTITION COLUMNS (
  airnow_date DATE
)
OPTIONS (
  format = 'NEWLINE_DELIMITED_JSON',
  uris = ['gs://marqusee-musa-assignment-3-data/air_quality/hourly/jsonl/*'],
  hive_partition_uri_prefix = 'gs://marqusee-musa-assignment-3-data/air_quality/hourly/jsonl'
)
```

### Hourly Observations — Parquet (hive-partitioned)

```sql
CREATE OR REPLACE EXTERNAL TABLE data_lake.hourly_observations_parquet_partitioned
WITH PARTITION COLUMNS (
  airnow_date DATE
)
OPTIONS (
  format = 'PARQUET',
  uris = ['gs://marqusee-musa-assignment-3-data/air_quality/hourly/parquet/*'],
  hive_partition_uri_prefix = 'gs://marqusee-musa-assignment-3-data/air_quality/hourly/parquet'
)
```

---

## Part 6: Analysis & Reflection

### 1. File Sizes

**Hourly data (single day):**

| Format  | File Size |
|---------|-----------|
| CSV     |17475 KB   |
| JSON-L  |45768 KB   |
| Parquet |795 KB     |

**Site locations:**

| Format     | File Size |
|------------|-----------|
| CSV        | 1024 KB   |
| JSON-L     | 3360 KB   |
| GeoParquet | 474 KB    |

**Analysis:**
> The GeoParquet files are consistently smallest, while the JSON-L files are largest. This is because Parquet stores similar data types
together in columns, allowing for more efficient storage (since it is a columnar storage format). JSON-L, meanwhile, is bigger than the csv because
json-l repeats key names for each line, and because it cannot use Parquet's storage techniques since it does not store data by column.

### 2. Format Anatomy

> The key differences between csv and json are:
-json can handle nested data while csv is flat
-json can handle many data types while csv deals only with plain text
-csv takes up less storage space than json, so is better for large datasets (so long as they are flat) and is faster to work with

### 3. Choosing Formats for BigQuery

> [Why is Parquet preferred over CSV or JSON-L? Consider performance and cost.]
Parquet uses columnar storage, where instead of being stored row by row, data is stored by column, and columns with like data types are stored together. This make Parquet perform faster for queries that only require certain columns--it doesn't need to read the whole row. This makes it faster at performing operations.
In addition, it has lower storage costs because it can apply specialized compression algorithms to each column (only possible because it stores by column).

### 4. Pipeline vs. Warehouse Joins

> [You kept hourly data and site locations as separate tables and joined them in BigQuery. What if you had joined them during the prepare step instead (denormalization)? What are the trade-offs of each approach?]

Keeping the site locations separate means they are in my data lake for future use--if someone else on my team uploaded more hourly data to the cloud, we could easily join the new data to the sites without them having to separately download the site files. Also, if something changed, like a name of a site, it would be easier to update everything by updating the site data in the cloud and rerunning the queries, vs starting the whole pipeline from scratch.

On the other hand, I did have to write and run additional scripts to upload the site data, which I would not have had to if I had joined it during the prepare step. In addition, I have to include the join every time I run a query that should include latitude and longitude data, which is more complex than having everything in one table.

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
> AirNow API: this person wants only a small amount of data, so API will be fine, but wants it as up-to-the-minute as possible, meaning AirNow is superior to AQS.

**b) An environmental justice advocate identifying neighborhoods with chronically poor air quality over the past decade:**
> AQS bulk downloads: This person wants historical data, meaning AQS is the right choice, and they want to access a broad range of locations and quality readings, so bulk downloads make more sense than API, which would limit the locations.

**c) A school administrator who needs automated morning alerts when AQI exceeds a threshold:**
> Airnow hourly files: This person wants contemporaneous data, so they should use AirNow, but they want to build a pipeline (getting automated alerts) rather than having a dashboard that they use manually. For that reason, they should avoid using the API resources, and create a pipeline using hourly files. This will also mean they have the files locally to share with others when they need to justify their decision to keep children indoors.
