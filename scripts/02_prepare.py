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
import datetime
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point


DATA_DIR = pathlib.Path(__file__).parent.parent / 'data'
RAW_DIR = DATA_DIR / 'raw'
PREPARED_DIR = DATA_DIR / 'prepared'
HOURLY_OUT = PREPARED_DIR / 'hourly'
SITES_OUT = PREPARED_DIR / 'sites'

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


def _load_hourly_for_date(date_str):
    """Read all 24 hourly .dat files for a date into a single DataFrame."""
    raw_day = RAW_DIR / date_str
    files = sorted(raw_day.glob('HourlyData_*.dat'))
    frames = []
    for f in files:
        df = pd.read_csv(
            f,
            sep='|',
            header=None,
            names=HOURLY_COLUMNS,
            dtype={'aqsid': str},
            encoding='latin-1',
            on_bad_lines='skip',
        )
        frames.append(df)
    return pd.concat(frames, ignore_index=True)


def _load_sites():
    """Load and deduplicate the most recent site locations file."""
    day_dirs = sorted([p for p in RAW_DIR.iterdir() if p.is_dir()])
    sites_file = None
    for d in reversed(day_dirs):
        candidate = d / 'Monitoring_Site_Locations_V2.dat'
        if candidate.exists() and candidate.stat().st_size > 0:
            sites_file = candidate
            break
    if sites_file is None:
        raise FileNotFoundError('No Monitoring_Site_Locations_V2.dat found in data/raw/')
    df = pd.read_csv(
        sites_file,
        sep='|',
        header=0,
        dtype={'StationID': str, 'AQSID': str, 'FullAQSID': str},
        encoding='latin-1',
        on_bad_lines='skip',
    )
    df = df.drop_duplicates(subset=['AQSID'], keep='first').reset_index(drop=True)
    return df


# --- Hourly observation data ---

def prepare_hourly_csv(date_str):
    HOURLY_OUT.mkdir(parents=True, exist_ok=True)
    df = _load_hourly_for_date(date_str)
    df.to_csv(HOURLY_OUT / f'{date_str}.csv', index=False)


def prepare_hourly_jsonl(date_str):
    HOURLY_OUT.mkdir(parents=True, exist_ok=True)
    df = _load_hourly_for_date(date_str)
    df.to_json(HOURLY_OUT / f'{date_str}.jsonl', orient='records', lines=True)


def prepare_hourly_parquet(date_str):
    HOURLY_OUT.mkdir(parents=True, exist_ok=True)
    df = _load_hourly_for_date(date_str)
    df.to_parquet(HOURLY_OUT / f'{date_str}.parquet', index=False)


# --- Site location data ---

def prepare_site_locations_csv():
    SITES_OUT.mkdir(parents=True, exist_ok=True)
    df = _load_sites()
    df.to_csv(SITES_OUT / 'site_locations.csv', index=False)


def prepare_site_locations_jsonl():
    SITES_OUT.mkdir(parents=True, exist_ok=True)
    df = _load_sites()
    df.to_json(SITES_OUT / 'site_locations.jsonl', orient='records', lines=True)


def prepare_site_locations_geoparquet():
    SITES_OUT.mkdir(parents=True, exist_ok=True)
    df = _load_sites()
    df = df[df['Latitude'].notna() & df['Longitude'].notna()]
    geometry = [Point(xy) for xy in zip(df['Longitude'], df['Latitude'])]
    gdf = gpd.GeoDataFrame(df, geometry=geometry, crs='EPSG:4326')
    gdf.to_parquet(SITES_OUT / 'site_locations.geoparquet', index=False)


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
