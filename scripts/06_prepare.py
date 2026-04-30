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
import datetime
import importlib.util
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point


DATA_DIR = pathlib.Path(__file__).parent.parent / 'data'
MERGED_OUT = DATA_DIR / 'prepared' / 'hourly_with_sites'

# Reuse the readers from 02_prepare.py
_spec = importlib.util.spec_from_file_location(
    'p02', pathlib.Path(__file__).parent / '02_prepare.py'
)
_p02 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_p02)


SITE_KEEP_COLS = [
    'AQSID',
    'FullAQSID',
    'SiteName',
    'Latitude',
    'Longitude',
    'Elevation',
    'CountryFIPS',
    'StateAbbreviation',
    'CountyName',
    'CBSA_Name',
]


def _merge(date_str):
    hourly = _p02._load_hourly_for_date(date_str)
    sites = _p02._load_sites()
    sites = sites[[c for c in SITE_KEEP_COLS if c in sites.columns]]
    merged = hourly.merge(
        sites, how='left', left_on='aqsid', right_on='AQSID'
    ).drop(columns=['AQSID'])
    return merged


def prepare_merged_csv(date_str):
    MERGED_OUT.mkdir(parents=True, exist_ok=True)
    merged = _merge(date_str)
    merged.to_csv(MERGED_OUT / f'{date_str}.csv', index=False)


def prepare_merged_jsonl(date_str):
    MERGED_OUT.mkdir(parents=True, exist_ok=True)
    merged = _merge(date_str)
    merged.to_json(MERGED_OUT / f'{date_str}.jsonl', orient='records', lines=True)


def prepare_merged_geoparquet(date_str):
    MERGED_OUT.mkdir(parents=True, exist_ok=True)
    merged = _merge(date_str)
    merged = merged[merged['Latitude'].notna() & merged['Longitude'].notna()]
    geometry = [Point(xy) for xy in zip(merged['Longitude'], merged['Latitude'])]
    gdf = gpd.GeoDataFrame(merged, geometry=geometry, crs='EPSG:4326')
    gdf.to_parquet(MERGED_OUT / f'{date_str}.geoparquet', index=False)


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
