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

import datetime
import importlib
import pathlib
import sys

import geopandas as gpd
import pandas as pd
from shapely.geometry import Point


SCRIPTS_DIR = pathlib.Path(__file__).parent
sys.path.insert(0, str(SCRIPTS_DIR))
_prep = importlib.import_module('02_prepare')

DATA_DIR = pathlib.Path(__file__).parent.parent / 'data'
PREPARED_DIR = DATA_DIR / 'prepared'

SITE_COLUMNS = [
    'AQSID',
    'FullAQSID',
    'SiteName',
    'Latitude',
    'Longitude',
    'CountryFIPS',
    'StateAbbreviation',
    'CountyName',
    'CBSA_Name',
    'MonitorType',
]


def _merge(date_str):
    hourly = _prep._load_hourly(date_str)
    sites = _prep._load_sites()
    keep = [c for c in SITE_COLUMNS if c in sites.columns]
    sites = sites[keep].copy()
    merged = hourly.merge(sites, how='left', left_on='aqsid', right_on='AQSID')
    return merged


def prepare_merged_csv(date_str):
    """Merge hourly observations with site locations and write as CSV."""
    out_dir = PREPARED_DIR / 'hourly_with_sites'
    out_dir.mkdir(parents=True, exist_ok=True)
    _merge(date_str).to_csv(out_dir / f'{date_str}.csv', index=False)


def prepare_merged_jsonl(date_str):
    """Merge hourly observations with site locations and write as JSON-L."""
    out_dir = PREPARED_DIR / 'hourly_with_sites'
    out_dir.mkdir(parents=True, exist_ok=True)
    _merge(date_str).to_json(out_dir / f'{date_str}.jsonl', orient='records', lines=True)


def prepare_merged_geoparquet(date_str):
    """Merge hourly observations with site locations and write as GeoParquet."""
    out_dir = PREPARED_DIR / 'hourly_with_sites'
    out_dir.mkdir(parents=True, exist_ok=True)
    df = _merge(date_str)
    df = df.dropna(subset=['Latitude', 'Longitude'])
    geometry = [Point(xy) for xy in zip(df['Longitude'], df['Latitude'])]
    gdf = gpd.GeoDataFrame(df, geometry=geometry, crs='EPSG:4326')
    gdf.to_parquet(out_dir / f'{date_str}.geoparquet', compression='snappy')


if __name__ == '__main__':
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
