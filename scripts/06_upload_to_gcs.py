"""
    Stretch challenge: Upload merged hourly + site location data to GCS.

    This script uploads the denormalized (merged) files produced by
    06_prepare.py to GCS with a hive-partitioned folder structure.

    Prerequisites:
        - Run `gcloud auth application-default login` to authenticate.
        - Part 6 prepare script (06_prepare.py) should be complete.

    Usage:
        python scripts/06_upload_to_gcs.py
"""

import datetime
import pathlib

from google.cloud import storage


DATA_DIR = pathlib.Path(__file__).parent.parent / 'data'

# TODO: Update this to your bucket name
BUCKET_NAME = 'musa5090-s26-xiaoqing-data'


def upload_merged_data():
    """Upload merged hourly data to GCS with hive-partitioned folder structure.

    Expected GCS structure:
        gs://<bucket>/air_quality/hourly_with_sites/csv/airnow_date=2024-07-01/data.csv
        gs://<bucket>/air_quality/hourly_with_sites/jsonl/airnow_date=2024-07-01/data.jsonl
        gs://<bucket>/air_quality/hourly_with_sites/geoparquet/airnow_date=2024-07-01/data.geoparquet
    """
    client = storage.Client()
    bucket = client.bucket(BUCKET_NAME)

    start_date = datetime.date(2024, 7, 1)
    end_date = datetime.date(2024, 7, 31)

    formats = [
        ('csv', 'csv'),
        ('jsonl', 'jsonl'),
        ('geoparquet', 'geoparquet'),
    ]

    current_date = start_date
    while current_date <= end_date:
        date_str = current_date.isoformat()
        partition = f'airnow_date={date_str}'

        for fmt, ext in formats:
            local_path = DATA_DIR / 'prepared' / 'hourly_with_sites' / f'{date_str}.{ext}'
            if not local_path.exists():
                print(f'  Skipping (not found): {local_path.name}')
                current_date += datetime.timedelta(days=1)
                continue
            blob_name = f'air_quality/hourly_with_sites/{fmt}/{partition}/data.{ext}'
            blob = bucket.blob(blob_name)
            blob.upload_from_filename(str(local_path))
            print(f'  Uploaded: gs://{BUCKET_NAME}/{blob_name}')

        current_date += datetime.timedelta(days=1)


if __name__ == '__main__':
    upload_merged_data()
    print('Done.')
