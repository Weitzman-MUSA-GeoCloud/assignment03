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

import pathlib
import re
from google.cloud import storage


DATA_DIR = pathlib.Path(__file__).parent.parent / 'data'
PREPARED_DIR = DATA_DIR / 'prepared'

BUCKET_NAME = 'assignment3-jasonfan-data'
GCS_PREFIX = 'air_quality'

DATE_RE = re.compile(r'^(\d{4}-\d{2}-\d{2})\.(csv|jsonl|parquet)$')

EXT_TO_FOLDER = {
    'csv': 'csv',
    'jsonl': 'jsonl',
    'parquet': 'parquet',
}


def upload_with_hive_partitioning():
    """Upload prepared hourly data to GCS with hive-partitioned folder structure."""
    client = storage.Client()
    bucket = client.bucket(BUCKET_NAME)

    hourly_dir = PREPARED_DIR / 'hourly'
    for f in sorted(hourly_dir.glob('*')):
        if not f.is_file():
            continue
        m = DATE_RE.match(f.name)
        if not m:
            continue
        date_str, ext = m.group(1), m.group(2)
        folder = EXT_TO_FOLDER[ext]
        blob_name = (
            f'{GCS_PREFIX}/hourly/{folder}/airnow_date={date_str}/data.{ext}'
        )
        bucket.blob(blob_name).upload_from_filename(str(f))
        print(f'  uploaded {blob_name}')


if __name__ == '__main__':
    upload_with_hive_partitioning()
    print('Done.')
