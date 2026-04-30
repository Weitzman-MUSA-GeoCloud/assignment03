"""
    Script to upload prepared data files to Google Cloud Storage (GCS).

    This script uploads the transformed files from data/prepared/ to a
    GCS bucket, preserving the folder structure so that BigQuery can
    use wildcard URIs to create external tables across multiple files.

    Prerequisites:
        - Run `gcloud auth application-default login` to authenticate.
        - Create a GCS bucket (manually or in this script).

    Usage:
        python scripts/03_upload_to_gcs.py
"""

import pathlib
from google.cloud import storage
from google.api_core.exceptions import Conflict


DATA_DIR = pathlib.Path(__file__).parent.parent / 'data'
PREPARED_DIR = DATA_DIR / 'prepared'

BUCKET_NAME = 'assignment3-jasonfan-data'
GCS_PREFIX = 'air_quality'
LOCATION = 'US'


def _ensure_bucket(client, bucket_name):
    try:
        bucket = client.create_bucket(bucket_name, location=LOCATION)
        print(f'Created bucket {bucket_name}')
    except Conflict:
        bucket = client.bucket(bucket_name)
    return bucket


def _upload_file(bucket, local_path, blob_name):
    blob = bucket.blob(blob_name)
    blob.upload_from_filename(str(local_path))
    print(f'  uploaded {blob_name}')


def upload_prepared_data():
    """Upload all prepared data files to GCS, preserving folder structure."""
    client = storage.Client()
    bucket = _ensure_bucket(client, BUCKET_NAME)

    hourly_dir = PREPARED_DIR / 'hourly'
    for f in sorted(hourly_dir.glob('*')):
        if f.is_file():
            _upload_file(bucket, f, f'{GCS_PREFIX}/hourly/{f.name}')

    sites_dir = PREPARED_DIR / 'sites'
    for f in sorted(sites_dir.glob('*')):
        if f.is_file():
            _upload_file(bucket, f, f'{GCS_PREFIX}/sites/{f.name}')


if __name__ == '__main__':
    upload_prepared_data()
    print('Done.')
