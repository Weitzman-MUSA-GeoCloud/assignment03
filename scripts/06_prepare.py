"""
    Stretch challenge: Prepare a denormalized (merged) dataset combining hourly
    observations with site location data.

    This script reads the prepared hourly and site location files from
    data/prepared/ and joins them together so that each observation row
    includes the site's latitude, longitude, and other metadata.

    Output files are written to data/prepared/hourly_with_sites/ with
    hive-partitioned folder structure:
        data/prepared/hourly_with_sites/csv/airnow_date=2024-07-01/data.csv
        data/prepared/hourly_with_sites/jsonl/airnow_date=2024-07-01/data.jsonl
        data/prepared/hourly_with_sites/geoparquet/airnow_date=2024-07-01/data.geoparquet

    Usage:
        python scripts/06_prepare.py
"""

import pathlib
import datetime
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point

DATA_DIR = pathlib.Path(__file__).parent.parent / 'data'
PREP_DIR = DATA_DIR / 'prepared'


def prepare_merged_for_date(date_str: str, sites_df: pd.DataFrame) -> None:
    hourly_path = PREP_DIR / 'hourly' / f'{date_str}.parquet'
    if not hourly_path.exists():
        print(f'  WARNING: Missing {hourly_path.name}, skipping.')
        return

    hourly_df = pd.read_parquet(hourly_path)

    merged = hourly_df.merge(sites_df, left_on='aqsid', right_on='AQSID', how='left')

    # Drop duplicate AQSID column from sites
    merged = merged.drop(columns=['AQSID'], errors='ignore')

    # Drop geometry column from sites (will rebuild for geoparquet)
    merged = merged.drop(columns=['geometry'], errors='ignore')

    # Clean non-UTF-8 characters
    for col in merged.select_dtypes(include='str').columns:
        merged[col] = merged[col].apply(
            lambda x: x.encode('utf-8', errors='ignore').decode('utf-8') if isinstance(x, str) else x
        )

    for fmt in ['csv', 'jsonl', 'geoparquet']:
        out_dir = PREP_DIR / 'hourly_with_sites' / fmt / f'airnow_date={date_str}'
        out_dir.mkdir(parents=True, exist_ok=True)

        if fmt == 'csv':
            merged.to_csv(out_dir / 'data.csv', index=False)
        elif fmt == 'jsonl':
            merged.to_json(out_dir / 'data.jsonl', orient='records', lines=True)
        elif fmt == 'geoparquet':
            geometry = [
                Point(lon, lat) if pd.notna(lon) and pd.notna(lat) else None
                for lon, lat in zip(merged['Longitude'], merged['Latitude'])
            ]
            gdf = gpd.GeoDataFrame(merged, geometry=geometry, crs='EPSG:4326')
            gdf.to_parquet(out_dir / 'data.geoparquet', index=False)

    print(f'  Wrote merged data for {date_str}')


if __name__ == '__main__':
    sites_df = pd.read_parquet(PREP_DIR / 'sites' / 'site_locations.geoparquet')

    start_date = datetime.date(2024, 7, 1)
    end_date   = datetime.date(2024, 7, 31)

    current = start_date
    while current <= end_date:
        print(f'\nPreparing merged data for {current.isoformat()}...')
        prepare_merged_for_date(current.isoformat(), sites_df)
        current += datetime.timedelta(days=1)

    print('\nDone.')