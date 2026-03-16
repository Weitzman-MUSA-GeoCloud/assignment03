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
import requests


DATA_DIR = pathlib.Path(__file__).parent.parent / 'data'

BASE_URL = 'https://s3-us-west-1.amazonaws.com/files.airnowtech.org/airnow'


def download_data_for_date(date_str):
    """Download AirNow data files for a single date.

    Downloads all 24 HourlyData files (hours 00-23) and the
    Monitoring_Site_Locations_V2.dat file for the specified date,
    saving them into data/raw/YYYY-MM-DD/.

    Args:
        date_str: Date string in 'YYYY-MM-DD' format. For example, '2024-07-01'.
    """
    # '2024-07-01' -> '20240701'
    date_compact = date_str.replace('-', '')
    year = date_str[:4]

    # 创建保存目录 data/raw/2024-07-01/
    save_dir = DATA_DIR / 'raw' / date_str
    save_dir.mkdir(parents=True, exist_ok=True)

    # 下载 24 个小时观测文件（00 到 23）
    for hour in range(24):
        hour_str = f'{hour:02d}'  # 0 -> '00', 9 -> '09', 23 -> '23'
        filename = f'HourlyData_{date_compact}{hour_str}.dat'
        url = f'{BASE_URL}/{year}/{date_compact}/{filename}'
        dest = save_dir / filename

        if dest.exists():
            print(f'  Already exists, skipping: {filename}')
            continue

        response = requests.get(url)
        response.raise_for_status()
        dest.write_bytes(response.content)
        print(f'  Downloaded: {filename}')

    # 下载站点位置文件
    sites_filename = 'Monitoring_Site_Locations_V2.dat'
    sites_url = f'{BASE_URL}/{year}/{date_compact}/{sites_filename}'
    sites_dest = save_dir / sites_filename

    if sites_dest.exists():
        print(f'  Already exists, skipping: {sites_filename}')
    else:
        response = requests.get(sites_url)
        response.raise_for_status()
        sites_dest.write_bytes(response.content)
        print(f'  Downloaded: {sites_filename}')


if __name__ == '__main__':
    import datetime

    # Download data for July 2024
    start_date = datetime.date(2024, 7, 1)
    end_date = datetime.date(2024, 7, 31)

    current_date = start_date
    while current_date <= end_date:
        print(f'Downloading data for {current_date}...')
        download_data_for_date(current_date.isoformat())
        current_date += datetime.timedelta(days=1)

    print('Done.')
