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

import os
import pathlib

from google.cloud import storage


DATA_DIR = pathlib.Path(__file__).parent.parent / 'data'
PREPARED_DIR = DATA_DIR / 'prepared' / 'hourly_with_sites'

BUCKET_NAME = os.environ.get('GCS_BUCKET', 'musa5090-s26-zhanchaoyang-data')
GCS_PREFIX = 'air_quality/hourly_with_sites'

EXTENSIONS = {
    '.csv': 'csv',
    '.jsonl': 'jsonl',
    '.geoparquet': 'geoparquet',
}


def upload_merged_data():
    """Upload merged hourly data to GCS with hive-partitioned folder structure.

    Expected GCS structure:
        gs://<bucket>/air_quality/hourly_with_sites/csv/airnow_date=2024-07-01/data.csv
        gs://<bucket>/air_quality/hourly_with_sites/jsonl/airnow_date=2024-07-01/data.jsonl
        gs://<bucket>/air_quality/hourly_with_sites/geoparquet/airnow_date=2024-07-01/data.geoparquet
    """
    client = storage.Client()
    bucket = client.bucket(BUCKET_NAME)
    if not bucket.exists():
        bucket = client.create_bucket(BUCKET_NAME, location='US')

    for path in sorted(PREPARED_DIR.iterdir()):
        if not path.is_file():
            continue
        fmt = EXTENSIONS.get(path.suffix.lower())
        if fmt is None:
            continue
        date_str = path.stem
        blob_name = f'{GCS_PREFIX}/{fmt}/airnow_date={date_str}/data{path.suffix}'
        print(f'  -> gs://{BUCKET_NAME}/{blob_name}')
        bucket.blob(blob_name).upload_from_filename(str(path))


if __name__ == '__main__':
    upload_merged_data()
    print('Done.')
