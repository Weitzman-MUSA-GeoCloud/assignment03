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
import urllib.request

DATA_DIR = pathlib.Path(__file__).parent.parent / 'data'


def download_data_for_date(date_str):
    """Download AirNow data files for a single date.

    Downloads all 24 HourlyData files (hours 00-23) and the
    Monitoring_Site_Locations_V2.dat file for the specified date,
    saving them into data/raw/YYYY-MM-DD/.

    Args:
        date_str: Date string in 'YYYY-MM-DD' format.
        For example, '2024-07-01'.
    """
    date = date_str.replace("-", "")
    year = date_str.split("-")[0]

    hours = [f"{h:02d}" for h in range(24)]

    url_base = (
        "https://s3-us-west-1.amazonaws.com/files.airnowtech.org/airnow"
    )

    output_dir = DATA_DIR / "raw" / date_str
    output_dir.mkdir(parents=True, exist_ok=True)

    for hour in hours:
        url_dat = f"{url_base}/{year}/{date}/HourlyData_{date}{hour}.dat"
        file_dat = output_dir / f"HourlyData_{date}{hour}.dat"
        try:
            urllib.request.urlretrieve(url_dat, file_dat)
        except Exception as e:
            print(f"Failed {url_dat}: {e}")

    url_ml = f"{url_base}/{year}/{date}/Monitoring_Site_Locations_V2.dat"
    file_ml = output_dir / "Monitoring_Site_Locations_V2.dat"

    try:
        urllib.request.urlretrieve(url_ml, file_ml)
    except Exception as e:
        print(f"Failed {url_ml}: {e}")

    print("Download completed:", date_str)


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
