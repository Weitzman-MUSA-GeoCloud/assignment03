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

import pathlib

from google.cloud import storage


DATA_DIR = pathlib.Path(__file__).parent.parent / 'data'

# TODO: Update this to your bucket name
BUCKET_NAME = 'musa5090-s26-lingxuangao-data'


def upload_merged_data():
    """Upload merged hourly data to GCS with hive-partitioned folder structure.

    Expected GCS structure:
        gs://<bucket>/air_quality/hourly_with_sites/csv/airnow_date=2024-07-01/data.csv
        gs://<bucket>/air_quality/hourly_with_sites/jsonl/airnow_date=2024-07-01/data.jsonl
        gs://<bucket>/air_quality/hourly_with_sites/geoparquet/airnow_date=2024-07-01/data.geoparquet
    """
    client = storage.Client()
    bucket = client.bucket(BUCKET_NAME)

    merged_dir = DATA_DIR / 'prepared' / 'hourly_with_sites'

    for filepath in sorted(merged_dir.glob('*.csv')):
        date_str = filepath.stem
        blob_name = f'air_quality/hourly_with_sites/csv/airnow_date={date_str}/data.csv'
        blob = bucket.blob(blob_name)
        blob.upload_from_filename(filepath)
        print(f'Uploaded gs://{BUCKET_NAME}/{blob_name}')

    for filepath in sorted(merged_dir.glob('*.jsonl')):
        date_str = filepath.stem
        blob_name = f'air_quality/hourly_with_sites/jsonl/airnow_date={date_str}/data.jsonl'
        blob = bucket.blob(blob_name)
        blob.upload_from_filename(filepath)
        print(f'Uploaded gs://{BUCKET_NAME}/{blob_name}')

    for filepath in sorted(merged_dir.glob('*.geoparquet')):
        date_str = filepath.stem
        blob_name = f'air_quality/hourly_with_sites/geoparquet/airnow_date={date_str}/data.geoparquet'
        blob = bucket.blob(blob_name)
        blob.upload_from_filename(filepath)
        print(f'Uploaded gs://{BUCKET_NAME}/{blob_name}')


if __name__ == '__main__':
    upload_merged_data()
    print('Done.')
