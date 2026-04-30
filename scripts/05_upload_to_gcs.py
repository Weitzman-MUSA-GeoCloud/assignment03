"""
    Script to re-upload prepared data to GCS using hive-partitioned folder structure.

    This script takes the same prepared files from Part 2 and uploads them
    to GCS with a hive-partitioned directory layout. Instead of flat files like:
        air_quality/hourly/2024-07-01.csv

    Files are organized as:
        air_quality/hourly/csv/airnow_date=2024-07-01/data.csv

    This enables BigQuery to automatically detect the partition key
    (airnow_date) and use it for query pruning, so queries filtering
    by date only scan the relevant files.

    This is a backfill of the upload step — you don't need to re-download
    or re-transform anything. You're just re-uploading the same files
    with a different folder structure.

    Prerequisites:
        - Run `gcloud auth application-default login` to authenticate.
        - Parts 1-3 should be complete (data already prepared and uploaded once).

    Usage:
        python scripts/05_upload_to_gcs.py
"""

import os
import pathlib

from google.cloud import storage


DATA_DIR = pathlib.Path(__file__).parent.parent / 'data'
PREPARED_DIR = DATA_DIR / 'prepared'

BUCKET_NAME = os.environ.get('GCS_BUCKET', 'musa5090-s26-zhanchaoyang-data')
GCS_PREFIX = 'air_quality'

EXTENSIONS = {
    '.csv': 'csv',
    '.jsonl': 'jsonl',
    '.parquet': 'parquet',
}


def upload_with_hive_partitioning():
    """Upload prepared hourly data to GCS with hive-partitioned folder structure.

    For each date's prepared files, upload them to GCS with the following
    folder structure:
        gs://<bucket>/air_quality/hourly/csv/airnow_date=2024-07-01/data.csv
        gs://<bucket>/air_quality/hourly/jsonl/airnow_date=2024-07-01/data.jsonl
        gs://<bucket>/air_quality/hourly/parquet/airnow_date=2024-07-01/data.parquet
    """
    client = storage.Client()
    bucket = client.bucket(BUCKET_NAME)
    if not bucket.exists():
        bucket = client.create_bucket(BUCKET_NAME, location='US')

    hourly_dir = PREPARED_DIR / 'hourly'
    for path in sorted(hourly_dir.iterdir()):
        if not path.is_file():
            continue
        fmt = EXTENSIONS.get(path.suffix.lower())
        if fmt is None:
            continue
        date_str = path.stem
        blob_name = (
            f'{GCS_PREFIX}/hourly/{fmt}/airnow_date={date_str}/data{path.suffix}'
        )
        print(f'  -> gs://{BUCKET_NAME}/{blob_name}')
        bucket.blob(blob_name).upload_from_filename(str(path))


if __name__ == '__main__':
    upload_with_hive_partitioning()
    print('Done.')
