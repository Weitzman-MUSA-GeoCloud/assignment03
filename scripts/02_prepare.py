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


def _load_hourly_for_date(date_str):
    """读取某天所有24个小时 .dat 文件，合并成一个 DataFrame。"""
    raw_dir = DATA_DIR / 'raw' / date_str
    frames = []
    for hour in range(24):
        date_compact = date_str.replace('-', '')
        filename = f'HourlyData_{date_compact}{hour:02d}.dat'
        filepath = raw_dir / filename
        if not filepath.exists():
            continue
        df = pd.read_csv(filepath, sep='|', header=None, names=HOURLY_COLUMNS,
                         encoding='latin-1')
        frames.append(df)
    return pd.concat(frames, ignore_index=True)


def _load_site_locations():
    """读取最新日期的站点位置文件，去重后返回 DataFrame。"""
    raw_dir = DATA_DIR / 'raw'
    # 取最新日期的文件夹（按名称排序取最后一个）
    date_dirs = sorted([d for d in raw_dir.iterdir() if d.is_dir()])
    sites_file = date_dirs[-1] / 'Monitoring_Site_Locations_V2.dat'
    df = pd.read_csv(sites_file, sep='|', header=0, encoding='latin-1')
    # 每个站点有多行（每种污染物一行），按 AQSID 去重，只保留第一行
    df = df.drop_duplicates(subset='AQSID', keep='first')
    return df


# --- Hourly observation data ---

def prepare_hourly_csv(date_str):
    out_dir = DATA_DIR / 'prepared' / 'hourly'
    out_dir.mkdir(parents=True, exist_ok=True)
    df = _load_hourly_for_date(date_str)
    df.to_csv(out_dir / f'{date_str}.csv', index=False)


def prepare_hourly_jsonl(date_str):
    out_dir = DATA_DIR / 'prepared' / 'hourly'
    out_dir.mkdir(parents=True, exist_ok=True)
    df = _load_hourly_for_date(date_str)
    df.to_json(out_dir / f'{date_str}.jsonl', orient='records', lines=True)


def prepare_hourly_parquet(date_str):
    out_dir = DATA_DIR / 'prepared' / 'hourly'
    out_dir.mkdir(parents=True, exist_ok=True)
    df = _load_hourly_for_date(date_str)
    df.to_parquet(out_dir / f'{date_str}.parquet', index=False)


# --- Site location data ---

def prepare_site_locations_csv():
    out_dir = DATA_DIR / 'prepared' / 'sites'
    out_dir.mkdir(parents=True, exist_ok=True)
    df = _load_site_locations()
    df.to_csv(out_dir / 'site_locations.csv', index=False)


def prepare_site_locations_jsonl():
    out_dir = DATA_DIR / 'prepared' / 'sites'
    out_dir.mkdir(parents=True, exist_ok=True)
    df = _load_site_locations()
    df.to_json(out_dir / 'site_locations.jsonl', orient='records', lines=True)


def prepare_site_locations_geoparquet():
    out_dir = DATA_DIR / 'prepared' / 'sites'
    out_dir.mkdir(parents=True, exist_ok=True)
    df = _load_site_locations()
    # 用经纬度创建点几何对象，转成 GeoDataFrame
    geometry = [Point(lon, lat) for lon, lat in zip(df['Longitude'], df['Latitude'])]
    gdf = gpd.GeoDataFrame(df, geometry=geometry, crs='EPSG:4326')
    gdf.to_parquet(out_dir / 'site_locations.geoparquet', index=False)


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
