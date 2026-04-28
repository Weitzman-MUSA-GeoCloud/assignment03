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
RAW_DIR  = DATA_DIR / 'raw'
PREP_DIR = DATA_DIR / 'prepared'

# Column names for hourly data (no header row in raw files)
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


def prepare_hourly_for_date(date_str: str) -> None:
    """Combine 24 hourly .dat files for a date into CSV, JSON-L, and Parquet.

    Args:
        date_str: Date string in 'YYYY-MM-DD' format, e.g. '2024-07-01'.
    """
    date     = datetime.date.fromisoformat(date_str)
    yyyymmdd = date.strftime('%Y%m%d')
    raw_dir  = RAW_DIR / date_str
    out_dir  = PREP_DIR / 'hourly'
    out_dir.mkdir(parents=True, exist_ok=True)

    frames = []
    for hour in range(24):
        hh       = f'{hour:02d}'
        filepath = raw_dir / f'HourlyData_{yyyymmdd}{hh}.dat'
        if not filepath.exists():
            print(f'  WARNING: Missing file {filepath.name}, skipping.')
            continue
        df = pd.read_csv(
            filepath,
            sep='|',
            header=None,
            names=HOURLY_COLUMNS,
            dtype=str,          # read everything as string first to avoid surprises
            encoding='latin-1', # AirNow files sometimes have non-UTF-8 characters
        )
        frames.append(df)

    if not frames:
        print(f'  No hourly files found for {date_str}, skipping.')
        return

    combined = pd.concat(frames, ignore_index=True)

    # Cast numeric columns after combining
    combined['gmt_offset'] = pd.to_numeric(combined['gmt_offset'], errors='coerce')
    combined['value']      = pd.to_numeric(combined['value'], errors='coerce')

    # Write outputs
    combined.to_csv(out_dir / f'{date_str}.csv', index=False)
    combined.to_json(out_dir / f'{date_str}.jsonl', orient='records', lines=True)
    combined.to_parquet(out_dir / f'{date_str}.parquet', index=False)

    print(f'  Wrote {len(combined):,} rows for {date_str}')


def prepare_site_locations(date_str: str) -> None:
    """Convert the monitoring site locations file to CSV, JSON-L, and GeoParquet.

    Deduplicates so there is one row per site (by AQSID), since the raw file
    has one row per site-parameter combination.

    Args:
        date_str: Date string pointing to which day's sites file to use.
                  Any date works; we only need one copy of the sites file.
    """
    raw_path = RAW_DIR / date_str / 'Monitoring_Site_Locations_V2.dat'
    out_dir  = PREP_DIR / 'sites'
    out_dir.mkdir(parents=True, exist_ok=True)

    if not raw_path.exists():
        print(f'  ERROR: Site locations file not found at {raw_path}')
        return

    df = pd.read_csv(
        raw_path,
        sep='|',
        header=0,           # this file has a header row
        dtype=str,
        encoding='latin-1',
    )

    # Normalize column names (strip whitespace)
    df.columns = df.columns.str.strip()

    # Deduplicate: one row per site, keeping first occurrence
    df = df.drop_duplicates(subset=['AQSID'], keep='first').reset_index(drop=True)

    # Cast lat/lon to float for geometry creation
    df['Latitude']  = pd.to_numeric(df['Latitude'],  errors='coerce')
    df['Longitude'] = pd.to_numeric(df['Longitude'], errors='coerce')

    # Drop rows where lat/lon couldn't be parsed
    df = df.dropna(subset=['Latitude', 'Longitude'])

    # Write CSV and JSON-L from the plain DataFrame
    df.to_csv(out_dir / 'site_locations.csv', index=False)
    df.to_json(out_dir / 'site_locations.jsonl', orient='records', lines=True)

    # Build GeoDataFrame and write GeoParquet
    geometry = [Point(lon, lat) for lon, lat in zip(df['Longitude'], df['Latitude'])]
    gdf = gpd.GeoDataFrame(df, geometry=geometry, crs='EPSG:4326')
    gdf.to_parquet(out_dir / 'site_locations.geoparquet', index=False)

    print(f'  Wrote {len(df):,} sites to sites/')


if __name__ == '__main__':
    start_date = datetime.date(2024, 7, 1)
    end_date   = datetime.date(2024, 7, 31)

    # Transform hourly data for every day in July
    current = start_date
    while current <= end_date:
        print(f'\nPreparing hourly data for {current.isoformat()}...')
        prepare_hourly_for_date(current.isoformat())
        current += datetime.timedelta(days=1)

    # Transform site locations once (using July 1st's copy)
    print('\nPreparing site locations...')
    prepare_site_locations(start_date.isoformat())

    print('\nDone.')