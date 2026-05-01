"""Prepare raw AirNow files as CSV, JSONL, Parquet, and GeoParquet."""

import pathlib
import datetime

import pandas as pd


DATA_DIR = pathlib.Path(__file__).parent.parent / 'data'
RAW_DIR = DATA_DIR / 'raw'
PREPARED_DIR = DATA_DIR / 'prepared'
HOURLY_PREPARED_DIR = PREPARED_DIR / 'hourly'
SITES_PREPARED_DIR = PREPARED_DIR / 'sites'
SITE_LOCATIONS_SOURCE_DATE = '2024-07-01'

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


def require_file(path):
    """Raise a clear error if an expected input file is missing."""
    if not path.exists():
        raise FileNotFoundError(f'Expected raw input file is missing: {path}')


def read_hourly_data_for_date(date_str):
    """Read and combine all 24 hourly raw AirNow files for one date."""
    date = datetime.date.fromisoformat(date_str)
    date_compact = date.strftime('%Y%m%d')
    raw_date_dir = RAW_DIR / date_str

    dataframes = []
    for hour in range(24):
        hour_str = f'{hour:02d}'
        hourly_path = raw_date_dir / f'HourlyData_{date_compact}{hour_str}.dat'
        require_file(hourly_path)

        print(f'Reading hourly raw file for {date_str} hour {hour_str}: {hourly_path}')
        hourly_df = pd.read_csv(
            hourly_path,
            sep='|',
            header=None,
            names=HOURLY_COLUMNS,
            dtype=str,
            encoding='latin1',
            keep_default_na=False,
        )
        dataframes.append(hourly_df)

    return pd.concat(dataframes, ignore_index=True)


def read_site_locations():
    """Read and deduplicate the AirNow monitoring site locations file."""
    site_path = RAW_DIR / SITE_LOCATIONS_SOURCE_DATE / 'Monitoring_Site_Locations_V2.dat'
    require_file(site_path)

    print(f'Reading site locations raw file: {site_path}')
    sites_df = pd.read_csv(
        site_path,
        sep='|',
        dtype=str,
        encoding='latin1',
        keep_default_na=False,
    )

    dedupe_column = find_column(sites_df, ['AQSID', 'FullAQSID', 'StationID', 'SiteCode'])
    print(f'Deduplicating site locations by {dedupe_column}.')
    return sites_df.drop_duplicates(subset=[dedupe_column], keep='first').reset_index(drop=True)


def find_column(dataframe, candidates):
    """Find a column by exact name first, then by case-insensitive name."""
    columns_by_lower = {column.lower(): column for column in dataframe.columns}

    for candidate in candidates:
        if candidate in dataframe.columns:
            return candidate

    for candidate in candidates:
        column = columns_by_lower.get(candidate.lower())
        if column is not None:
            return column

    raise ValueError(
        f'Could not find any of these expected columns: {", ".join(candidates)}'
    )


def write_hourly_csv(date_str, hourly_df):
    HOURLY_PREPARED_DIR.mkdir(parents=True, exist_ok=True)
    output_path = HOURLY_PREPARED_DIR / f'{date_str}.csv'
    hourly_df.to_csv(output_path, index=False)
    print(f'Wrote hourly CSV for {date_str}: {output_path}')


def write_hourly_jsonl(date_str, hourly_df):
    HOURLY_PREPARED_DIR.mkdir(parents=True, exist_ok=True)
    output_path = HOURLY_PREPARED_DIR / f'{date_str}.jsonl'
    hourly_df.to_json(output_path, orient='records', lines=True)
    print(f'Wrote hourly JSONL for {date_str}: {output_path}')


def write_hourly_parquet(date_str, hourly_df):
    HOURLY_PREPARED_DIR.mkdir(parents=True, exist_ok=True)
    output_path = HOURLY_PREPARED_DIR / f'{date_str}.parquet'
    hourly_df.to_parquet(output_path, engine='pyarrow', index=False)
    print(f'Wrote hourly Parquet for {date_str}: {output_path}')


def write_site_locations_csv(sites_df):
    SITES_PREPARED_DIR.mkdir(parents=True, exist_ok=True)
    output_path = SITES_PREPARED_DIR / 'site_locations.csv'
    sites_df.to_csv(output_path, index=False)
    print(f'Wrote site locations CSV: {output_path}')


def write_site_locations_jsonl(sites_df):
    SITES_PREPARED_DIR.mkdir(parents=True, exist_ok=True)
    output_path = SITES_PREPARED_DIR / 'site_locations.jsonl'
    sites_df.to_json(output_path, orient='records', lines=True)
    print(f'Wrote site locations JSONL: {output_path}')


def write_site_locations_geoparquet(sites_df):
    import geopandas as gpd

    SITES_PREPARED_DIR.mkdir(parents=True, exist_ok=True)
    latitude_column = find_column(sites_df, ['Latitude', 'Lat'])
    longitude_column = find_column(sites_df, ['Longitude', 'Lon', 'Long'])

    latitudes = pd.to_numeric(sites_df[latitude_column], errors='coerce')
    longitudes = pd.to_numeric(sites_df[longitude_column], errors='coerce')

    if latitudes.isna().any() or longitudes.isna().any():
        raise ValueError(
            f'Found missing or invalid coordinates in {latitude_column}/{longitude_column}.'
        )

    sites_gdf = gpd.GeoDataFrame(
        sites_df,
        geometry=gpd.points_from_xy(longitudes, latitudes),
        crs='EPSG:4326',
    )

    output_path = SITES_PREPARED_DIR / 'site_locations.geoparquet'
    sites_gdf.to_parquet(output_path, index=False)
    print(f'Wrote site locations GeoParquet: {output_path}')


def prepare_hourly_csv(date_str):
    """Convert raw hourly files for one date to CSV."""
    hourly_df = read_hourly_data_for_date(date_str)
    write_hourly_csv(date_str, hourly_df)


def prepare_hourly_jsonl(date_str):
    """Convert raw hourly files for one date to newline-delimited JSON."""
    hourly_df = read_hourly_data_for_date(date_str)
    write_hourly_jsonl(date_str, hourly_df)


def prepare_hourly_parquet(date_str):
    """Convert raw hourly files for one date to Parquet."""
    hourly_df = read_hourly_data_for_date(date_str)
    write_hourly_parquet(date_str, hourly_df)


def prepare_site_locations_csv():
    """Convert deduplicated monitoring site locations to CSV."""
    sites_df = read_site_locations()
    write_site_locations_csv(sites_df)


def prepare_site_locations_jsonl():
    """Convert deduplicated monitoring site locations to JSONL."""
    sites_df = read_site_locations()
    write_site_locations_jsonl(sites_df)


def prepare_site_locations_geoparquet():
    """Convert deduplicated monitoring site locations to GeoParquet."""
    sites_df = read_site_locations()
    write_site_locations_geoparquet(sites_df)


if __name__ == '__main__':
    start_date = datetime.date(2024, 7, 1)
    end_date = datetime.date(2024, 7, 31)

    current_date = start_date
    while current_date <= end_date:
        date_str = current_date.isoformat()
        print(f'Preparing hourly data for {date_str}...')
        hourly_data = read_hourly_data_for_date(date_str)
        write_hourly_csv(date_str, hourly_data)
        write_hourly_jsonl(date_str, hourly_data)
        write_hourly_parquet(date_str, hourly_data)
        current_date += datetime.timedelta(days=1)

    print('Preparing site locations...')
    site_locations = read_site_locations()
    write_site_locations_csv(site_locations)
    write_site_locations_jsonl(site_locations)
    write_site_locations_geoparquet(site_locations)

    print('Done.')
