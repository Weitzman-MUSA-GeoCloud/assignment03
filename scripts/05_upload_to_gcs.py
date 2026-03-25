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
from google.cloud import storage
from dotenv import load_dotenv
load_dotenv()


DATA_DIR = pathlib.Path(__file__).parent.parent / 'data'

# TODO: Update this to your bucket name
BUCKET_NAME = 'marqusee-musa-assignment-3-data'


def upload_with_hive_partitioning():
    """Upload prepared hourly data to GCS with hive-partitioned folder structure.

    For each date's prepared files, upload them to GCS with the following
    folder structure:
        gs://<bucket>/air_quality/hourly/csv/airnow_date=2024-07-01/data.csv
        gs://<bucket>/air_quality/hourly/jsonl/airnow_date=2024-07-01/data.jsonl
        gs://<bucket>/air_quality/hourly/parquet/airnow_date=2024-07-01/data.parquet

    The site locations files don't need hive partitioning (they're not
    date-partitioned), so you can re-upload them as-is or skip them.
    """
    # Upload the downloaded files to cloud storage
    
    prepared_dir = DATA_DIR / 'prepared'
    storage_client = storage.Client()        
    bucket = storage_client.bucket(BUCKET_NAME)  #
    for file_path in prepared_dir.rglob('*'):
        if 'hourly' not in str(file_path):
            continue
        if file_path.is_file():
            date_str = file_path.stem  # e.g. '2024-07-01' from '2024-07-01.csv'
            format_folder = file_path.suffix.lstrip('.')  # gets 'csv', 'jsonl', or 'parquet'
            blobname = f'air_quality/hourly/{format_folder}/airnow_date={date_str}/{file_path.name}'.replace('\\', '/')
            blob = bucket.blob(blobname)
            blob.upload_from_filename(file_path)
            print(f'Uploaded {blobname} to {BUCKET_NAME}')


if __name__ == '__main__':
    upload_with_hive_partitioning()
    print('Done.')
