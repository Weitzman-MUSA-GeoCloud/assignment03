"""
    Script to transform raw AirNow data files into BigQuery-compatible formats.

    This script reads the raw .dat files downloaded by 01_extract.py and converts
    them into CSV, JSON-L, and Parquet formats suitable for loading into
    BigQuery as external tables.

    Hourly observation data is converted to: CSV, JSON-L, Parquet
    Site location data is converted to: CSV, JSON-L, GeoParquet (with point geometry)

    Usage:
        python scripts/02_prepare.py
"""

import pathlib
import csv
import pyarrow as pa
import pyarrow.parquet as pq
import json
import pyproj
from shapely import wkt
import geopandas as gpd
from shapely import wkt, Point
from shapely.geometry import mapping
import fiona


DATA_DIR = pathlib.Path(__file__).parent.parent / 'data'
RAW_DATA_DIR = DATA_DIR / 'raw'
PREPARED_DATA_DIR = DATA_DIR / 'prepared'

HOURLY_COLUMNS = [
    'valid_date',
    'valid_time',
    'aqsid',
    'site_name',
    'gmt_offset',
    'parameter_name',
    'reporting_units',
    'value',
    'data_source',
]


# --- Hourly observation data ---

def prepare_hourly_csv(date_str):
    """Convert raw hourly .dat files for a date to a single CSV file.

    Reads all 24 HourlyData_*.dat files from data/raw/<date>/,
    combines them into a single dataset, assigns column names,
    and writes to data/prepared/hourly/<date>.csv.

    Args:
        date_str: Date string in 'YYYY-MM-DD' format.
    """
    year  = date_str[0:4]   
    month = date_str[5:7]   
    day   = date_str[8:10] 
    all_rows = []

    hourly_files = [RAW_DATA_DIR / date_str / f'HourlyData_{year}{month}{day}{hour:02d}.dat' for hour in range(24)]

    for hourly_path in hourly_files:
        with hourly_path.open('r', encoding='latin-1') as f:
            reader = csv.DictReader(f, fieldnames=HOURLY_COLUMNS, delimiter='|')
            rows = list(reader)

        if not rows:
            continue

        all_rows.extend(rows)
    # Write to CSV
    output_folder = PREPARED_DATA_DIR / 'hourly'
    output_path = PREPARED_DATA_DIR / 'hourly' / f'{date_str}.csv'
    output_folder.mkdir(parents=True, exist_ok=True)

    with output_path.open('w', encoding='latin-1', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=HOURLY_COLUMNS)
        writer.writeheader()       # writes the column names as the first row
        writer.writerows(all_rows) # writes all rows at once

#Think I'm done w/ this one
def prepare_hourly_jsonl(date_str):
    """Convert raw hourly .dat files for a date to newline-delimited JSON.

    Reads all 24 HourlyData_*.dat files from data/raw/<date>/,
    combines them, and writes one JSON object per line to
    data/prepared/hourly/<date>.jsonl.

    Args:
        date_str: Date string in 'YYYY-MM-DD' format.
    """
    year  = date_str[0:4]   
    month = date_str[5:7]   
    day   = date_str[8:10] 
    all_rows = []

    hourly_files = [RAW_DATA_DIR / date_str / f'HourlyData_{year}{month}{day}{hour:02d}.dat' for hour in range(24)]

    for hourly_path in hourly_files:
        with hourly_path.open('r', encoding='latin-1') as f:
            reader = csv.DictReader(f, fieldnames=HOURLY_COLUMNS, delimiter='|')
            rows = list(reader)

        if not rows:
            continue

        all_rows.extend(rows)

    # Write to jsonl
    output_folder = PREPARED_DATA_DIR / 'hourly'
    output_path = PREPARED_DATA_DIR / 'hourly' / f'{date_str}.jsonl'
    output_folder.mkdir(parents=True, exist_ok=True)

    # ✅ JSONL
    with output_path.open('w', encoding='latin-1') as f:
        for row in all_rows:
            f.write(json.dumps(row) + '\n')



#Think I'm done w/ this one
def prepare_hourly_parquet(date_str):
    """Convert raw hourly .dat files for a date to Parquet format.

    Reads all 24 HourlyData_*.dat files from data/raw/<date>/,
    combines them, and writes to data/prepared/hourly/<date>.parquet.

    Args:
        date_str: Date string in 'YYYY-MM-DD' format.
    """

    year  = date_str[0:4]   
    month = date_str[5:7]   
    day   = date_str[8:10] 
    all_rows = []

    hourly_files = [RAW_DATA_DIR / date_str / f'HourlyData_{year}{month}{day}{hour:02d}.dat' for hour in range(24)]

    for hourly_path in hourly_files:
        with hourly_path.open('r', encoding='latin-1') as f:
            reader = csv.DictReader(f, fieldnames=HOURLY_COLUMNS, delimiter='|')
            rows = list(reader)

        if not rows:
            continue

        all_rows.extend(rows)
    
    # Build column arrays
    columns = {name: [row[name] for row in all_rows] for name in HOURLY_COLUMNS}
    
    # Write to Parquet
    output_folder = PREPARED_DATA_DIR / 'hourly'
    output_path = PREPARED_DATA_DIR / 'hourly' / f'{date_str}.parquet'
    output_folder.mkdir(parents=True, exist_ok=True)

    table = pa.table({name: pa.array(values) for name, values in columns.items()})
    pq.write_table(table, output_path)


# --- Site location data ---

def prepare_site_locations_csv():
    """Convert monitoring site locations to CSV.

    Reads the Monitoring_Site_Locations_V2.dat file, deduplicates
    so there is one row per site (the raw file has one row per
    site-parameter combination), and writes to
    data/prepared/sites/site_locations.csv.

    Use the most recent date's file from data/raw/.
    """

    prepared_filename= PREPARED_DATA_DIR / "sites/site_locations.csv"
    raw_data_folders = sorted(RAW_DATA_DIR.iterdir())
    most_recent = raw_data_folders[-1]
    raw_filename = most_recent / f'Monitoring_{most_recent.name.replace("-", "")}.dat' #finds the most recent one and chooses it

    # Load the data from the DAT file
    with open(raw_filename, 'r', encoding='latin-1') as f:
        reader = csv.DictReader(f, delimiter='|')
        data = list(reader)

    # Dedupe
    seen = {}
    for row in data:
        seen[row['AQSID']] = row

    data = list(seen.values())

    # Write to csv

    output_folder = PREPARED_DATA_DIR / 'sites'
    output_folder.mkdir(parents=True, exist_ok=True) #creating folder

    with open(prepared_filename, 'w', encoding='latin-1', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)

    print(f'Processed data into {prepared_filename}')



def prepare_site_locations_jsonl():
    """Convert monitoring site locations to newline-delimited JSON.

    Reads the Monitoring_Site_Locations_V2.dat file, deduplicates
    so there is one row per site (the raw file has one row per
    site-parameter combination), and writes to
    data/prepared/sites/site_locations.jsonl.

    Use the most recent date's file from data/raw/.
    """
    prepared_filename= PREPARED_DATA_DIR / "sites/site_locations.jsonl"
    raw_data_folders = sorted(RAW_DATA_DIR.iterdir())
    most_recent = raw_data_folders[-1]
    raw_filename = most_recent / f'Monitoring_{most_recent.name.replace("-", "")}.dat' #finds the most recent one and chooses it

    # Load the data from the DAT file
    with open(raw_filename, 'r', encoding='latin-1') as f:
        reader = csv.DictReader(f, delimiter='|')
        data = list(reader)

    # Dedupe
    seen = {}
    for row in data:
        seen[row['AQSID']] = row
    data = list(seen.values())

    # make jsonl

    output_folder = PREPARED_DATA_DIR / 'sites'
    output_folder.mkdir(parents=True, exist_ok=True) #creating folder

    with open(prepared_filename, 'w', encoding='latin-1') as f:
        for row in data:
            row['geog'] = f'POINT({row["Longitude"]} {row["Latitude"]})'
            f.write(json.dumps(row) + '\n')


def prepare_site_locations_geoparquet():
    """Convert monitoring site locations to GeoParquet with point geometry.

    Reads the Monitoring_Site_Locations_V2.dat file, deduplicates
    so there is one row per site (the raw file has one row per
    site-parameter combination), creates point geometries from
    latitude and longitude, and writes to
    data/prepared/sites/site_locations.geoparquet.

    Use the most recent date's file from data/raw/.
    """

    prepared_filename= PREPARED_DATA_DIR / "sites/site_locations.parquet"
    raw_data_folders = sorted(RAW_DATA_DIR.iterdir())
    most_recent = raw_data_folders[-1]
    raw_filename = most_recent / f'Monitoring_{most_recent.name.replace("-", "")}.dat' #finds the most recent one and chooses it


    output_folder = PREPARED_DATA_DIR / 'sites'
    output_folder.mkdir(parents=True, exist_ok=True) #creating folder

    # Load the data from the DAT file
    with open(raw_filename, 'r', encoding='latin-1') as f:
        reader = csv.DictReader(f, delimiter='|')
        data = list(reader)

    # Dedupe
    seen = {}
    for row in data:
        seen[row['AQSID']] = row
    data = list(seen.values())

    prop_names = [k for k in data[0].keys() if k not in ('Longitude', 'Latitude')]
    properties_schema = {k: 'str' for k in prop_names}
    

    geometry = [Point(float(row['Longitude']), float(row['Latitude'])) for row in data]
    gdf = gpd.GeoDataFrame(data, geometry=geometry, crs='EPSG:4326')
    gdf.to_parquet(prepared_filename)

    # make geoparquet





if __name__ == '__main__':
    import datetime

    # Prepare site locations (only need to do this once)
    print('Preparing site locations...')
    prepare_site_locations_csv()
    prepare_site_locations_jsonl()
    prepare_site_locations_geoparquet()

    # Prepare hourly data for each day in July 2024 (backfill)
    start_date = datetime.date(2024, 7, 1)
    end_date = datetime.date(2024, 7, 31)

    current_date = start_date
    while current_date <= end_date:
        date_str = current_date.isoformat()
        print(f'Preparing hourly data for {date_str}...')
        prepare_hourly_csv(date_str)
        prepare_hourly_jsonl(date_str)
        prepare_hourly_parquet(date_str)
        current_date += datetime.timedelta(days=1)

    print('Done.')
