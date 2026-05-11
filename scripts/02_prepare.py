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

import geopandas as gpd
import pandas as pd
from shapely.geometry import Point


DATA_DIR = pathlib.Path(__file__).parent.parent / 'data'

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


def _read_hourly_data(date_str):
    """Read and combine all 24 hourly .dat files for a given date."""
    date_compact = date_str.replace('-', '')
    raw_dir = DATA_DIR / 'raw' / date_str

    dfs = []
    for hour in range(24):
        filename = f'HourlyData_{date_compact}{hour:02d}.dat'
        filepath = raw_dir / filename
        df = pd.read_csv(
            filepath,
            sep='|',
            header=None,
            names=HOURLY_COLUMNS,
            encoding='latin-1',
        )
        dfs.append(df)

    return pd.concat(dfs, ignore_index=True)


def _read_site_locations():
    """Read the most recent site locations file and deduplicate by AQSID."""
    raw_dir = DATA_DIR / 'raw'
    date_dirs = sorted(d for d in raw_dir.iterdir() if d.is_dir())

    for date_dir in reversed(date_dirs):
        filepath = date_dir / 'Monitoring_Site_Locations_V2.dat'
        if filepath.exists():
            df = pd.read_csv(filepath, sep='|', encoding='latin-1')
            # One row per site (raw file has one row per site-parameter combination)
            df = df.drop_duplicates(subset=['AQSID'])
            return df

    raise FileNotFoundError('No Monitoring_Site_Locations_V2.dat file found in data/raw/.')


# --- Hourly observation data ---

def prepare_hourly_csv(date_str):
    """Convert raw hourly .dat files for a date to a single CSV file.

    Reads all 24 HourlyData_*.dat files from data/raw/<date>/,
    combines them into a single dataset, assigns column names,
    and writes to data/prepared/hourly/<date>.csv.

    Args:
        date_str: Date string in 'YYYY-MM-DD' format.
    """
    df = _read_hourly_data(date_str)
    output_dir = DATA_DIR / 'prepared' / 'hourly'
    output_dir.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_dir / f'{date_str}.csv', index=False)


def prepare_hourly_jsonl(date_str):
    """Convert raw hourly .dat files for a date to newline-delimited JSON.

    Reads all 24 HourlyData_*.dat files from data/raw/<date>/,
    combines them, and writes one JSON object per line to
    data/prepared/hourly/<date>.jsonl.

    Args:
        date_str: Date string in 'YYYY-MM-DD' format.
    """
    df = _read_hourly_data(date_str)
    output_dir = DATA_DIR / 'prepared' / 'hourly'
    output_dir.mkdir(parents=True, exist_ok=True)
    df.to_json(output_dir / f'{date_str}.jsonl', orient='records', lines=True)


def prepare_hourly_parquet(date_str):
    """Convert raw hourly .dat files for a date to Parquet format.

    Reads all 24 HourlyData_*.dat files from data/raw/<date>/,
    combines them, and writes to data/prepared/hourly/<date>.parquet.

    Args:
        date_str: Date string in 'YYYY-MM-DD' format.
    """
    df = _read_hourly_data(date_str)
    output_dir = DATA_DIR / 'prepared' / 'hourly'
    output_dir.mkdir(parents=True, exist_ok=True)
    df.to_parquet(output_dir / f'{date_str}.parquet', index=False)


# --- Site location data ---

def prepare_site_locations_csv():
    """Convert monitoring site locations to CSV.

    Reads the Monitoring_Site_Locations_V2.dat file, deduplicates
    so there is one row per site (the raw file has one row per
    site-parameter combination), and writes to
    data/prepared/sites/site_locations.csv.

    Use the most recent date's file from data/raw/.
    """
    df = _read_site_locations()
    output_dir = DATA_DIR / 'prepared' / 'sites'
    output_dir.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_dir / 'site_locations.csv', index=False)


def prepare_site_locations_jsonl():
    """Convert monitoring site locations to newline-delimited JSON.

    Reads the Monitoring_Site_Locations_V2.dat file, deduplicates
    so there is one row per site (the raw file has one row per
    site-parameter combination), and writes to
    data/prepared/sites/site_locations.jsonl.

    Use the most recent date's file from data/raw/.
    """
    df = _read_site_locations()
    output_dir = DATA_DIR / 'prepared' / 'sites'
    output_dir.mkdir(parents=True, exist_ok=True)
    df.to_json(output_dir / 'site_locations.jsonl', orient='records', lines=True)


def prepare_site_locations_geoparquet():
    """Convert monitoring site locations to GeoParquet with point geometry.

    Reads the Monitoring_Site_Locations_V2.dat file, deduplicates
    so there is one row per site (the raw file has one row per
    site-parameter combination), creates point geometries from
    latitude and longitude, and writes to
    data/prepared/sites/site_locations.geoparquet.

    Use the most recent date's file from data/raw/.
    """
    df = _read_site_locations()
    geometry = [Point(lon, lat) for lon, lat in zip(df['Longitude'], df['Latitude'])]
    gdf = gpd.GeoDataFrame(df, geometry=geometry, crs='EPSG:4326')
    output_dir = DATA_DIR / 'prepared' / 'sites'
    output_dir.mkdir(parents=True, exist_ok=True)
    gdf.to_parquet(output_dir / 'site_locations.geoparquet')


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
