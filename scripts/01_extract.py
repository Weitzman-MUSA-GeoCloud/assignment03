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
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed


DATA_DIR = pathlib.Path(__file__).parent.parent / 'data'
BASE_URL = 'https://s3-us-west-1.amazonaws.com/files.airnowtech.org/airnow'


def _download_file(url, dest_path):
    if dest_path.exists() and dest_path.stat().st_size > 0:
        return f'skip {dest_path.name}'
    resp = requests.get(url, timeout=60)
    if resp.status_code == 200:
        dest_path.write_bytes(resp.content)
        return f'ok   {dest_path.name}'
    return f'FAIL {dest_path.name} ({resp.status_code})'


def download_data_for_date(date_str):
    """Download AirNow data files for a single date.

    Downloads all 24 HourlyData files (hours 00-23) and the
    Monitoring_Site_Locations_V2.dat file for the specified date,
    saving them into data/raw/YYYY-MM-DD/.

    Args:
        date_str: Date string in 'YYYY-MM-DD' format. For example, '2024-07-01'.
    """
    d = datetime.date.fromisoformat(date_str)
    yyyy = f'{d.year:04d}'
    yyyymmdd = d.strftime('%Y%m%d')

    out_dir = DATA_DIR / 'raw' / date_str
    out_dir.mkdir(parents=True, exist_ok=True)

    targets = []
    for hour in range(24):
        fname = f'HourlyData_{yyyymmdd}{hour:02d}.dat'
        url = f'{BASE_URL}/{yyyy}/{yyyymmdd}/{fname}'
        targets.append((url, out_dir / fname))

    sites_fname = 'Monitoring_Site_Locations_V2.dat'
    targets.append((
        f'{BASE_URL}/{yyyy}/{yyyymmdd}/{sites_fname}',
        out_dir / sites_fname,
    ))

    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = [pool.submit(_download_file, url, dest) for url, dest in targets]
        for fut in as_completed(futures):
            result = fut.result()
            if result.startswith('FAIL'):
                print(f'  {result}')


if __name__ == '__main__':
    start_date = datetime.date(2024, 7, 1)
    end_date = datetime.date(2024, 7, 31)

    current_date = start_date
    while current_date <= end_date:
        print(f'Downloading data for {current_date}...')
        download_data_for_date(current_date.isoformat())
        current_date += datetime.timedelta(days=1)

    print('Done.')
