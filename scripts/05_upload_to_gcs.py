"""Upload hourly files to GCS using Hive-style date partitions."""

import pathlib
import datetime

from google.cloud import storage


DATA_DIR = pathlib.Path(__file__).parent.parent / 'data'
PREPARED_HOURLY_DIR = DATA_DIR / 'prepared' / 'hourly'

PROJECT_ID = 'musa5090-assignment3'
BUCKET_NAME = 'musa5090-s26-sereinx11-data'


def require_file(path):
    """Raise a clear error if an expected prepared file is missing."""
    if not path.exists():
        raise FileNotFoundError(f'Expected prepared hourly file is missing: {path}')
    if not path.is_file():
        raise FileNotFoundError(f'Expected a prepared hourly file, but found: {path}')


def upload_file(bucket, local_path, destination_blob_name):
    """Upload one local file to a GCS object."""
    gcs_uri = f'gs://{bucket.name}/{destination_blob_name}'
    print(f'Uploading {local_path} -> {gcs_uri}')
    blob = bucket.blob(destination_blob_name)
    blob.upload_from_filename(str(local_path))


def upload_with_hive_partitioning():
    """Upload prepared hourly files to airnow_date=YYYY-MM-DD prefixes."""
    client = storage.Client(project=PROJECT_ID)
    bucket = client.bucket(BUCKET_NAME)

    start_date = datetime.date(2024, 7, 1)
    end_date = datetime.date(2024, 7, 31)
    formats = {
        'csv': 'csv',
        'jsonl': 'jsonl',
        'parquet': 'parquet',
    }

    current_date = start_date
    while current_date <= end_date:
        date_str = current_date.isoformat()

        for extension, format_folder in formats.items():
            local_path = PREPARED_HOURLY_DIR / f'{date_str}.{extension}'
            require_file(local_path)

            destination_blob_name = (
                f'air_quality/hourly/{format_folder}/'
                f'airnow_date={date_str}/data.{extension}'
            )
            upload_file(bucket, local_path, destination_blob_name)

        current_date += datetime.timedelta(days=1)


if __name__ == '__main__':
    upload_with_hive_partitioning()
    print('Done.')
