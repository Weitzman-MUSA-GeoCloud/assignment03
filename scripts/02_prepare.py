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

import datetime
import pathlib

import pandas as pd
import geopandas as gpd
from shapely.geometry import Point


DATA_DIR = pathlib.Path(__file__).parent.parent / 'data'
RAW_DIR = DATA_DIR / 'raw'
PREPARED_DIR = DATA_DIR / 'prepared'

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


def _load_hourly(date_str):
    raw_day = RAW_DIR / date_str
    files = sorted(raw_day.glob('HourlyData_*.dat'))
    if not files:
        raise FileNotFoundError(f'No HourlyData_*.dat files found in {raw_day}')

    frames = []
    for path in files:
        df = pd.read_csv(
            path,
            sep='|',
            header=None,
            names=HOURLY_COLUMNS,
            dtype=str,
            encoding='latin-1',
            on_bad_lines='skip',
        )
        frames.append(df)
    combined = pd.concat(frames, ignore_index=True)
    combined['gmt_offset'] = pd.to_numeric(combined['gmt_offset'], errors='coerce')
    combined['value'] = pd.to_numeric(combined['value'], errors='coerce')
    return combined


def _latest_sites_path():
    candidates = sorted(RAW_DIR.glob('*/Monitoring_Site_Locations_V2.dat'))
    if not candidates:
        raise FileNotFoundError('No Monitoring_Site_Locations_V2.dat files found under data/raw/')
    return candidates[-1]


def _load_sites():
    path = _latest_sites_path()
    df = pd.read_csv(path, sep='|', dtype=str, encoding='latin-1', on_bad_lines='skip')
    df = df.drop_duplicates(subset=['AQSID'], keep='first').reset_index(drop=True)
    for col in ('Latitude', 'Longitude', 'Elevation', 'GMT_Offset'):
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
    return df


# --- Hourly observation data ---

def prepare_hourly_csv(date_str):
    """Convert raw hourly .dat files for a date to a single CSV file."""
    out_dir = PREPARED_DIR / 'hourly'
    out_dir.mkdir(parents=True, exist_ok=True)
    df = _load_hourly(date_str)
    df.to_csv(out_dir / f'{date_str}.csv', index=False)


def prepare_hourly_jsonl(date_str):
    """Convert raw hourly .dat files for a date to newline-delimited JSON."""
    out_dir = PREPARED_DIR / 'hourly'
    out_dir.mkdir(parents=True, exist_ok=True)
    df = _load_hourly(date_str)
    df.to_json(out_dir / f'{date_str}.jsonl', orient='records', lines=True)


def prepare_hourly_parquet(date_str):
    """Convert raw hourly .dat files for a date to Parquet format."""
    out_dir = PREPARED_DIR / 'hourly'
    out_dir.mkdir(parents=True, exist_ok=True)
    df = _load_hourly(date_str)
    df.to_parquet(out_dir / f'{date_str}.parquet', index=False, compression='snappy')


# --- Site location data ---

def prepare_site_locations_csv():
    """Convert monitoring site locations to CSV."""
    out_dir = PREPARED_DIR / 'sites'
    out_dir.mkdir(parents=True, exist_ok=True)
    _load_sites().to_csv(out_dir / 'site_locations.csv', index=False)


def prepare_site_locations_jsonl():
    """Convert monitoring site locations to newline-delimited JSON."""
    out_dir = PREPARED_DIR / 'sites'
    out_dir.mkdir(parents=True, exist_ok=True)
    _load_sites().to_json(out_dir / 'site_locations.jsonl', orient='records', lines=True)


def prepare_site_locations_geoparquet():
    """Convert monitoring site locations to GeoParquet with point geometry."""
    out_dir = PREPARED_DIR / 'sites'
    out_dir.mkdir(parents=True, exist_ok=True)
    df = _load_sites()
    df = df.dropna(subset=['Latitude', 'Longitude'])
    geometry = [Point(xy) for xy in zip(df['Longitude'], df['Latitude'])]
    gdf = gpd.GeoDataFrame(df, geometry=geometry, crs='EPSG:4326')
    gdf.to_parquet(out_dir / 'site_locations.geoparquet', compression='snappy')


if __name__ == '__main__':
    print('Preparing site locations...')
    prepare_site_locations_csv()
    prepare_site_locations_jsonl()
    prepare_site_locations_geoparquet()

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
