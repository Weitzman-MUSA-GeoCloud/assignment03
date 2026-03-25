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

--join
SELECT h.*,
    s.latitude,
    s.longitude
FROM data_lake.hourly_observations_csv AS h
JOIN data_lake.site_locations_csv AS s
    ON h.aqsid = s.aqsid;