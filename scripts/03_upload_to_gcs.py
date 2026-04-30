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

import os
import pathlib

from google.cloud import storage


DATA_DIR = pathlib.Path(__file__).parent.parent / 'data'
PREPARED_DIR = DATA_DIR / 'prepared'

BUCKET_NAME = os.environ.get('GCS_BUCKET', 'musa5090-s26-zhanchaoyang-data')
GCS_PREFIX = 'air_quality'


def _get_or_create_bucket(client, bucket_name):
    bucket = client.bucket(bucket_name)
    if not bucket.exists():
        print(f'Creating bucket gs://{bucket_name} (location=US)...')
        bucket = client.create_bucket(bucket_name, location='US')
    return bucket


def _upload_file(bucket, local_path, blob_name):
    blob = bucket.blob(blob_name)
    print(f'  -> gs://{bucket.name}/{blob_name}')
    blob.upload_from_filename(str(local_path))


def upload_prepared_data():
    """Upload all prepared data files to GCS.

    Uploads the contents of data/prepared/ to the GCS bucket,
    preserving the folder structure under a prefix of 'air_quality/'.

    Expected GCS structure:
        gs://<bucket>/air_quality/hourly/2024-07-01.csv
        gs://<bucket>/air_quality/hourly/2024-07-01.jsonl
        gs://<bucket>/air_quality/hourly/2024-07-01.parquet
        ...
        gs://<bucket>/air_quality/sites/site_locations.csv
        gs://<bucket>/air_quality/sites/site_locations.jsonl
        gs://<bucket>/air_quality/sites/site_locations.geoparquet
    """
    client = storage.Client()
    bucket = _get_or_create_bucket(client, BUCKET_NAME)

    hourly_dir = PREPARED_DIR / 'hourly'
    if hourly_dir.exists():
        for path in sorted(hourly_dir.iterdir()):
            if path.is_file():
                _upload_file(bucket, path, f'{GCS_PREFIX}/hourly/{path.name}')

    sites_dir = PREPARED_DIR / 'sites'
    if sites_dir.exists():
        for path in sorted(sites_dir.iterdir()):
            if path.is_file():
                _upload_file(bucket, path, f'{GCS_PREFIX}/sites/{path.name}')


if __name__ == '__main__':
    upload_prepared_data()
    print('Done.')
