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
import glob

import pandas as pd
import geopandas as gpd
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


# --- Hourly observation data ---

def _load_hourly_for_date(date_str):
    """Read all 24 hourly .dat files for a date into a single DataFrame."""
    raw_dir = DATA_DIR / 'raw' / date_str
    dat_files = sorted(raw_dir.glob('HourlyData_*.dat'))

    if not dat_files:
        raise FileNotFoundError(f'No hourly .dat files found in {raw_dir}')

    dfs = []
    for f in dat_files:
        try:
            df = pd.read_csv(f, sep='|', header=None, names=HOURLY_COLUMNS,
                             encoding='latin-1')
            dfs.append(df)
        except Exception as e:
            print(f'  Warning: could not read {f.name}: {e}')

    return pd.concat(dfs, ignore_index=True)


def prepare_hourly_csv(date_str):
    """Convert raw hourly .dat files for a date to a single CSV file."""
    out_dir = DATA_DIR / 'prepared' / 'hourly'
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f'{date_str}.csv'

    df = _load_hourly_for_date(date_str)
    df.to_csv(out_path, index=False)
    print(f'  Wrote {out_path} ({len(df):,} rows)')


def prepare_hourly_jsonl(date_str):
    """Convert raw hourly .dat files for a date to newline-delimited JSON."""
    out_dir = DATA_DIR / 'prepared' / 'hourly'
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f'{date_str}.jsonl'

    df = _load_hourly_for_date(date_str)
    df.to_json(out_path, orient='records', lines=True)
    print(f'  Wrote {out_path} ({len(df):,} rows)')


def prepare_hourly_parquet(date_str):
    """Convert raw hourly .dat files for a date to Parquet format."""
    out_dir = DATA_DIR / 'prepared' / 'hourly'
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f'{date_str}.parquet'

    df = _load_hourly_for_date(date_str)
    df.to_parquet(out_path, index=False)
    print(f'  Wrote {out_path} ({len(df):,} rows)')


# --- Site location data ---

def _load_site_locations():
    """Load and deduplicate site locations from the most recent raw date."""
    # Use the most recent date folder available
    raw_dirs = sorted((DATA_DIR / 'raw').glob('2024-07-*'))
    if not raw_dirs:
        raise FileNotFoundError('No raw data directories found under data/raw/')

    # Try from the last date backwards until we find the file
    sites_df = None
    for raw_dir in reversed(raw_dirs):
        sites_file = raw_dir / 'Monitoring_Site_Locations_V2.dat'
        if sites_file.exists():
            sites_df = pd.read_csv(sites_file, sep='|', header=0,
                                   encoding='latin-1')
            print(f'  Using site locations from {raw_dir.name}')
            break

    if sites_df is None:
        raise FileNotFoundError('Could not find Monitoring_Site_Locations_V2.dat')

    # Deduplicate: one row per site (raw file has one row per site-parameter)
    sites_df = sites_df.drop_duplicates(subset=['AQSID']).reset_index(drop=True)
    return sites_df


def prepare_site_locations_csv():
    """Convert monitoring site locations to CSV."""
    out_dir = DATA_DIR / 'prepared' / 'sites'
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / 'site_locations.csv'

    df = _load_site_locations()
    df.to_csv(out_path, index=False)
    print(f'  Wrote {out_path} ({len(df):,} sites)')


def prepare_site_locations_jsonl():
    """Convert monitoring site locations to newline-delimited JSON."""
    out_dir = DATA_DIR / 'prepared' / 'sites'
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / 'site_locations.jsonl'

    df = _load_site_locations()
    df.to_json(out_path, orient='records', lines=True)
    print(f'  Wrote {out_path} ({len(df):,} sites)')


def prepare_site_locations_geoparquet():
    """Convert monitoring site locations to GeoParquet with point geometry."""
    out_dir = DATA_DIR / 'prepared' / 'sites'
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / 'site_locations.geoparquet'

    df = _load_site_locations()

    # Create point geometries from Latitude and Longitude columns
    geometry = [
        Point(lon, lat)
        for lon, lat in zip(df['Longitude'], df['Latitude'])
    ]
    gdf = gpd.GeoDataFrame(df, geometry=geometry, crs='EPSG:4326')
    gdf.to_parquet(out_path, index=False)
    print(f'  Wrote {out_path} ({len(gdf):,} sites)')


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
