"""
    Script to extract AirNow data files for a range of dates.

    This script downloads hourly air quality observation data and monitoring
    site location data from the EPA's AirNow program. Files are saved into
    a date-organized folder structure under data/raw/.

    AirNow files are hosted at:
        https://files.airnowtech.org/?prefix=airnow/

    Usage:
        python scripts/01_extract.py
"""

import pathlib
import datetime
import urllib.request

DATA_DIR = pathlib.Path(__file__).parent.parent / 'data'
BASE_URL = 'https://s3-us-west-1.amazonaws.com/files.airnowtech.org/airnow'

def download_file(url: str, dest_path: pathlib.Path) -> None:
    """Download a single file from url to dest_path, skipping if already present."""
    if dest_path.exists():
        print(f'  Skipping (already exists): {dest_path.name}')
        return
    print(f'  Downloading: {dest_path.name}')
    try:
        urllib.request.urlretrieve(url, dest_path)
    except Exception as e:
        print(f'  ERROR downloading {url}: {e}')


def download_data_for_date(date_str):
    """Download AirNow data files for a single date.

    Downloads all 24 HourlyData files (hours 00-23) and the
    Monitoring_Site_Locations_V2.dat file for the specified date,
    saving them into data/raw/YYYY-MM-DD/.

    Args:
        date_str: Date string in 'YYYY-MM-DD' format. For example, '2024-07-01'.
    """
    date     = datetime.date.fromisoformat(date_str)
    yyyymmdd = date.strftime('%Y%m%d')
    yyyy     = date.strftime('%Y')

    out_dir = DATA_DIR / 'raw' / date_str
    out_dir.mkdir(parents=True, exist_ok=True)

    for hour in range(24):
        hh       = f'{hour:02d}'
        filename = f'HourlyData_{yyyymmdd}{hh}.dat'
        url      = f'{BASE_URL}/{yyyy}/{yyyymmdd}/{filename}'
        download_file(url, out_dir / filename)

    sites_filename = 'Monitoring_Site_Locations_V2.dat'
    sites_url      = f'{BASE_URL}/{yyyy}/{yyyymmdd}/{sites_filename}'
    download_file(sites_url, out_dir / sites_filename)


if __name__ == '__main__':
    # Download data for July 2024
    start_date = datetime.date(2024, 7, 1)
    end_date   = datetime.date(2024, 7, 31)

    current_date = start_date
    while current_date <= end_date:
        print(f'Downloading data for {current_date}...')
        download_data_for_date(current_date.isoformat())
        current_date += datetime.timedelta(days=1)

    print('Done.')