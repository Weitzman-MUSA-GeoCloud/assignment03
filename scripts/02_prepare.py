"""
    Script to transform raw AirNow data files into BigQuery-compatible formats.

    This script reads the raw .dat files downloaded by 01_extract.py
    and converts them into CSV, JSON-L, and Parquet formats
    suitable for loading into BigQuery as external tables.

    Hourly observation data is converted to: CSV, JSON-L, Parquet
    Site location data is converted to:
        - CSV
        - JSON-L
        - GeoParquet (with point geometry)

    Usage:
        python scripts/02_prepare.py
"""

import pathlib
import os

import pandas as pd
import geopandas as gpd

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
def prepare_hourly(date_str):
    path = DATA_DIR / "raw" / date_str
    file_list = sorted(os.listdir(path))

    output_file_base = DATA_DIR / "prepared" / "hourly"
    output_file_base.mkdir(parents=True, exist_ok=True)

    timeframes = []

    for item in file_list:
        if item.lower().startswith("hourly"):
            try:
                df = pd.read_csv(
                    path / item,
                    delimiter="|",
                    encoding="hp-roman8",
                    names=HOURLY_COLUMNS
                )
                timeframes.append(df)
            except Exception as e:
                print(f"Warning: failed to read {item}: {e}")

    if not timeframes:
        raise ValueError(f"No hourly files for {path}")

    df = pd.concat(timeframes, ignore_index=True)
    df_clean = df.drop_duplicates()

    df_clean.to_csv(
        output_file_base / f"{date_str}.csv",
        index=False
    )
    df_clean.to_json(
        output_file_base / f"{date_str}.jsonl",
        orient="records",
        lines=True
    )
    df_clean.to_parquet(
        output_file_base / f"{date_str}.parquet"
    )


# --- Site location data ---

def prepare_site_locations():
    """Convert monitoring site locations to CSV.

    Reads the most recent Monitoring_Site_Locations_V2.dat file,
    deduplicates so there is one row per site (the raw file
    has one row per site-parameter combination), and
    writes tabular data to:

    - data/prepared/sites/site_locations.csv.
    - data/prepared/sites/site_locations.jsonl.

    then converts to geospatial format based on latitude and
    longitude values and writes to:
    - data/prepared/sites/site_locations.geoparquet.
    """

    output_file_base = DATA_DIR / "prepared" / "sites"
    output_file_base.mkdir(parents=True, exist_ok=True)

    root = DATA_DIR / "raw"
    dirs = sorted(os.listdir(root), reverse=True)
    loc_file = []

    for dir in dirs:
        path = root / dir
        for i in os.listdir(path):
            if i.lower().startswith("monitoring"):
                loc_file.append(path / i)
                break
        if loc_file:
            print(f"Using site locations file from: {dir}")
            break

    df = pd.read_csv(
        loc_file[0],
        delimiter="|",
        encoding="hp-roman8"
    )

    df_clean = df.drop_duplicates(["StationID"])

    df_clean.to_csv(
        output_file_base / "site_locations.csv",
        index=False
    )

    df_clean.to_json(
        output_file_base / "site_locations.jsonl",
        orient="records",
        lines=True
    )

    gdf_clean = gpd.GeoDataFrame(
        df_clean,
        geometry=gpd.points_from_xy(
            df_clean.Longitude,
            df_clean.Latitude
        ),
        crs="EPSG:4326"

    )
    gdf_clean.to_parquet(
        output_file_base / "site_locations.geoparquet"
    )


if __name__ == '__main__':
    import datetime

    # set dates for analysis
    start_date = datetime.date(2024, 7, 1)
    end_date = datetime.date(2024, 7, 31)

    # Prepare site locations (only need to do this once)
    print('Preparing site locations...')
    prepare_site_locations()

    # Prepare hourly data for each day in July 2024 (backfill)
    current_date = start_date
    while current_date <= end_date:
        date_str = current_date.isoformat()
        print(f'Preparing hourly data for {date_str}...')
        prepare_hourly(date_str)

        current_date += datetime.timedelta(days=1)

    print('Done.')
