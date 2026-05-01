"""Download AirNow hourly observations and site locations for July 2024."""

import pathlib
import datetime

import requests


DATA_DIR = pathlib.Path(__file__).parent.parent / 'data'
AIRNOW_BASE_URL = 'https://s3-us-west-1.amazonaws.com/files.airnowtech.org/airnow'
DOWNLOAD_TIMEOUT = (10, 60)


def download_file(url, output_path, label):
    """Download one file unless it already exists with content."""
    if output_path.exists() and output_path.stat().st_size > 0:
        print(f'Skipping {label}: {output_path} already exists.')
        return

    print(f'Downloading {label}: {url}')
    temp_path = output_path.with_suffix(output_path.suffix + '.part')

    try:
        with requests.get(url, stream=True, timeout=DOWNLOAD_TIMEOUT) as response:
            response.raise_for_status()

            with temp_path.open('wb') as file:
                for chunk in response.iter_content(chunk_size=1024 * 1024):
                    if chunk:
                        file.write(chunk)

        temp_path.replace(output_path)
    except Exception:
        if temp_path.exists():
            temp_path.unlink()
        raise


def download_data_for_date(date_str):
    """Download all hourly files and the site locations file for one date."""
    date = datetime.date.fromisoformat(date_str)
    date_compact = date.strftime('%Y%m%d')
    year = date.strftime('%Y')

    output_dir = DATA_DIR / 'raw' / date_str
    output_dir.mkdir(parents=True, exist_ok=True)

    for hour in range(24):
        hour_str = f'{hour:02d}'
        filename = f'HourlyData_{date_compact}{hour_str}.dat'
        url = f'{AIRNOW_BASE_URL}/{year}/{date_compact}/{filename}'
        output_path = output_dir / filename
        download_file(url, output_path, f'{date_str} hour {hour_str}')

    site_filename = 'Monitoring_Site_Locations_V2.dat'
    site_url = f'{AIRNOW_BASE_URL}/{year}/{date_compact}/{site_filename}'
    site_output_path = output_dir / site_filename
    download_file(site_url, site_output_path, f'{date_str} monitoring site locations')


if __name__ == '__main__':
    start_date = datetime.date(2024, 7, 1)
    end_date = datetime.date(2024, 7, 31)

    current_date = start_date
    while current_date <= end_date:
        print(f'Downloading data for {current_date}...')
        download_data_for_date(current_date.isoformat())
        current_date += datetime.timedelta(days=1)

    print('Done.')
