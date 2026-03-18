"""
    Script to re-upload prepared data to GCS using hive-partitioned folder structure.

    Files are organized as:
        air_quality/hourly/csv/airnow_date=2024-07-01/data.csv
        air_quality/hourly/jsonl/airnow_date=2024-07-01/data.jsonl
        air_quality/hourly/parquet/airnow_date=2024-07-01/data.parquet

    Usage:
        python scripts/05_upload_to_gcs.py
"""

import pathlib
from google.cloud import storage


DATA_DIR = pathlib.Path(__file__).parent.parent / 'data'

BUCKET_NAME = 'musa5090-s26-mayaano-data'
PROJECT_ID = 'project-90eada03-7af6-49f6-ada'


def upload_with_hive_partitioning():
    """Upload prepared hourly data to GCS with hive-partitioned folder structure."""
    client = storage.Client(project=PROJECT_ID)
    bucket = client.bucket(BUCKET_NAME)

    hourly_dir = DATA_DIR / 'prepared' / 'hourly'

    for local_path in sorted(hourly_dir.iterdir()):
        if not local_path.is_file():
            continue

        # Extract date from filename: 2024-07-01.csv -> date_str='2024-07-01', ext='csv'
        stem = local_path.stem        # '2024-07-01'
        ext = local_path.suffix[1:]   # 'csv', 'jsonl', or 'parquet'

        # Build hive-partitioned blob path
        blob_name = f'air_quality/hourly/{ext}/airnow_date={stem}/data.{ext}'

        blob = bucket.blob(blob_name)
        blob.upload_from_filename(str(local_path))
        print(f'  Uploaded: gs://{BUCKET_NAME}/{blob_name}')

    print(f'Hive-partitioned upload complete.')


if __name__ == '__main__':
    upload_with_hive_partitioning()
    print('Done.')
