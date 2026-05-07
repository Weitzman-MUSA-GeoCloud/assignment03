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


def _load_hourly_data(date_str):
    """Read and combine all 24 hourly .dat files for a date into a DataFrame."""
    date_compact = date_str.replace('-', '')
    dfs = []
    for hour in range(24):
        hour_str = str(hour).zfill(2)
        filename = f'HourlyData_{date_compact}{hour_str}.dat'
        file_path = DATA_DIR / 'raw' / date_str / filename
        df = pd.read_csv(
            file_path, sep='|', header=None, names=HOURLY_COLUMNS,
            encoding='latin-1', dtype=str,
        )
        dfs.append(df)
    return pd.concat(dfs, ignore_index=True)


def _load_site_locations():
    """Read and deduplicate the site locations file from the most recent raw date."""
    raw_dir = DATA_DIR / 'raw'
    dates = sorted(d.name for d in raw_dir.iterdir() if d.is_dir())
    most_recent = dates[-1]
    site_file = raw_dir / most_recent / 'Monitoring_Site_Locations_V2.dat'
    df = pd.read_csv(site_file, sep='|', header=0, encoding='latin-1', dtype=str)
    df = df.drop_duplicates(subset='AQSID', keep='first').reset_index(drop=True)
    return df


def _merge(date_str):
    """Load and join hourly observations with site locations on AQSID."""
    hourly = _load_hourly_data(date_str)
    sites = _load_site_locations()
    merged = hourly.merge(sites, left_on='aqsid', right_on='AQSID', how='left')
    merged = merged.drop(columns=['AQSID'])
    return merged


def prepare_merged_csv(date_str):
    """Merge hourly observations with site locations and write as CSV.

    Reads the hourly .dat files for the given date and the site locations
    file, joins them on AQSID, and writes to
    data/prepared/hourly_with_sites/<date>.csv.

    Args:
        date_str: Date string in 'YYYY-MM-DD' format.
    """
    merged = _merge(date_str)
    output_dir = DATA_DIR / 'prepared' / 'hourly_with_sites'
    output_dir.mkdir(parents=True, exist_ok=True)
    merged.to_csv(output_dir / f'{date_str}.csv', index=False)


def prepare_merged_jsonl(date_str):
    """Merge hourly observations with site locations and write as JSON-L.

    Reads the hourly .dat files for the given date and the site locations
    file, joins them on AQSID, and writes to
    data/prepared/hourly_with_sites/<date>.jsonl.

    Args:
        date_str: Date string in 'YYYY-MM-DD' format.
    """
    merged = _merge(date_str)
    output_dir = DATA_DIR / 'prepared' / 'hourly_with_sites'
    output_dir.mkdir(parents=True, exist_ok=True)
    merged.to_json(output_dir / f'{date_str}.jsonl', orient='records', lines=True)


def prepare_merged_geoparquet(date_str):
    """Merge hourly observations with site locations and write as GeoParquet.

    Reads the hourly .dat files for the given date and the site locations
    file, joins them on AQSID, creates point geometries from the site's
    latitude and longitude, and writes to
    data/prepared/hourly_with_sites/<date>.geoparquet.

    Args:
        date_str: Date string in 'YYYY-MM-DD' format.
    """
    merged = _merge(date_str)
    merged['Latitude'] = pd.to_numeric(merged['Latitude'], errors='coerce')
    merged['Longitude'] = pd.to_numeric(merged['Longitude'], errors='coerce')
    geometry = [
        Point(lon, lat) if pd.notna(lat) and pd.notna(lon) else None
        for lat, lon in zip(merged['Latitude'], merged['Longitude'])
    ]
    gdf = gpd.GeoDataFrame(merged, geometry=geometry, crs='EPSG:4326')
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
