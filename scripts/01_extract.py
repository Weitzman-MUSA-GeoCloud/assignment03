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
import time
from urllib.request import urlopen

DATA_DIR = pathlib.Path(__file__).parent.parent / 'data'


def download_data_for_date(date_str):
    """Download AirNow data files for a single date.

    Downloads all 24 HourlyData files (hours 00-23) and the
    Monitoring_Site_Locations_V2.dat file for the specified date,
    saving them into data/raw/YYYY-MM-DD/.

    Args:
        date_str: Date string in 'YYYY-MM-DD' format. For example, '2024-07-01'.


    """
    year  = date_str[0:4]   
    month = date_str[5:7]   
    day   = date_str[8:10] 
    save_dir = DATA_DIR / 'raw' / date_str 
    monitoring_url = f"https://s3-us-west-1.amazonaws.com/files.airnowtech.org/airnow/{year}/{year}{month}{day}/Monitoring_Site_Locations_V2.dat"
    save_dir.mkdir(parents=True, exist_ok=True)
    monitoring_save_path = f'{save_dir}/Monitoring_{year}{month}{day}.dat'


    for attempt in range(3):
        try:
            with urlopen(monitoring_url) as response:
                with open(monitoring_save_path, 'wb') as f:
                    while chunk := response.read(1024 * 1024):
                        f.write(chunk)
            break
        except Exception as e:
            print(f'  Attempt {attempt+1} failed: {e}')
            time.sleep(5)

    for hour in range(24):
        hour_str = f"{hour:02d}"
        hourly_save_path = save_dir / f'HourlyData_{year}{month}{day}{hour_str}.dat'
        hourly_url = f"https://s3-us-west-1.amazonaws.com/files.airnowtech.org/airnow/{year}/{year}{month}{day}/HourlyData_{year}{month}{day}{hour_str}.dat"
        
        for attempt in range(3):  # try up to 3 times
            try:
                with urlopen(hourly_url) as response:
                    with open(hourly_save_path, 'wb') as f:
                        while chunk := response.read(1024 * 1024):
                            f.write(chunk)
                break  # success, stop retrying
            except Exception as e:
                print(f'  Attempt {attempt+1} failed: {e}')
                time.sleep(5)  # wait 5 seconds before retrying

    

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
