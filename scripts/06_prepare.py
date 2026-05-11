"""
    Stretch challenge: Prepare merged hourly + site location data.

    This script joins the hourly observation data with site location data
    during the prepare step (denormalization), producing files where
    each observation row includes the site's latitude, longitude, and
    other geographic metadata.

    This is the alternative to the approach in Part 4, where hourly data
    and site locations were kept as separate tables and joined at query
    time in BigQuery.

    This is a backfill of the prepare step — you're re-processing the
    same raw data you already downloaded, but with a different
    transformation that produces a richer output.

    Usage:
        python scripts/06_prepare.py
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
            df = df.drop_duplicates(subset=['AQSID'])
            return df

    raise FileNotFoundError('No Monitoring_Site_Locations_V2.dat file found in data/raw/.')


def _merge(date_str):
    """Load hourly data and join with site locations on AQSID."""
    hourly = _read_hourly_data(date_str)
    sites = _read_site_locations()
    merged = hourly.merge(
        sites[['AQSID', 'Latitude', 'Longitude', 'StateAbbreviation', 'CountyName', 'SiteName']],
        left_on='aqsid',
        right_on='AQSID',
        how='left',
    ).drop(columns=['AQSID'])
    return merged


def prepare_merged_csv(date_str):
    """Merge hourly observations with site locations and write as CSV.

    Reads the hourly .dat files for the given date and the site locations
    file, joins them on AQSID, and writes to
    data/prepared/hourly_with_sites/<date>.csv.

    Args:
        date_str: Date string in 'YYYY-MM-DD' format.
    """
    df = _merge(date_str)
    output_dir = DATA_DIR / 'prepared' / 'hourly_with_sites'
    output_dir.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_dir / f'{date_str}.csv', index=False)


def prepare_merged_jsonl(date_str):
    """Merge hourly observations with site locations and write as JSON-L.

    Reads the hourly .dat files for the given date and the site locations
    file, joins them on AQSID, and writes to
    data/prepared/hourly_with_sites/<date>.jsonl.

    Args:
        date_str: Date string in 'YYYY-MM-DD' format.
    """
    df = _merge(date_str)
    output_dir = DATA_DIR / 'prepared' / 'hourly_with_sites'
    output_dir.mkdir(parents=True, exist_ok=True)
    df.to_json(output_dir / f'{date_str}.jsonl', orient='records', lines=True)


def prepare_merged_geoparquet(date_str):
    """Merge hourly observations with site locations and write as GeoParquet.

    Reads the hourly .dat files for the given date and the site locations
    file, joins them on AQSID, creates point geometries from the site's
    latitude and longitude, and writes to
    data/prepared/hourly_with_sites/<date>.geoparquet.

    Args:
        date_str: Date string in 'YYYY-MM-DD' format.
    """
    df = _merge(date_str)
    geometry = [
        Point(lon, lat) if pd.notna(lon) and pd.notna(lat) else None
        for lon, lat in zip(df['Longitude'], df['Latitude'])
    ]
    gdf = gpd.GeoDataFrame(df, geometry=geometry, crs='EPSG:4326')
    output_dir = DATA_DIR / 'prepared' / 'hourly_with_sites'
    output_dir.mkdir(parents=True, exist_ok=True)
    gdf.to_parquet(output_dir / f'{date_str}.geoparquet')


if __name__ == '__main__':
    import datetime

    # Backfill: prepare merged data for each day in July 2024
    start_date = datetime.date(2024, 7, 1)
    end_date = datetime.date(2024, 7, 31)

    current_date = start_date
    while current_date <= end_date:
        date_str = current_date.isoformat()
        print(f'Preparing merged data for {date_str}...')
        prepare_merged_csv(date_str)
        prepare_merged_jsonl(date_str)
        prepare_merged_geoparquet(date_str)
        current_date += datetime.timedelta(days=1)

    print('Done.')
