"""
    Script to upload prepared data files to Google Cloud Storage (GCS).

    Prerequisites:
        - Run `gcloud auth application-default login` to authenticate.
        - Create a GCS bucket (manually or in this script).

    Usage:
        python scripts/03_upload_to_gcs.py
"""

import pathlib
from google.cloud import storage


DATA_DIR = pathlib.Path(__file__).parent.parent / 'data'

BUCKET_NAME = 'musa5090-s26-mayaano-data'
PROJECT_ID = 'project-90eada03-7af6-49f6-ada'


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
    client = storage.Client(project=PROJECT_ID)

    # Create bucket if it doesn't exist
    try:
        bucket = client.get_bucket(BUCKET_NAME)
        print(f'Using existing bucket: {BUCKET_NAME}')
    except Exception:
        bucket = client.create_bucket(BUCKET_NAME, location='us-central1')
        print(f'Created bucket: {BUCKET_NAME}')

    prepared_dir = DATA_DIR / 'prepared'

    # Walk through all files in data/prepared/
    for local_path in sorted(prepared_dir.rglob('*')):
        if not local_path.is_file():
            continue

        # Build the GCS blob path: air_quality/hourly/... or air_quality/sites/...
        # Use as_posix() to ensure forward slashes on Windows
        relative = local_path.relative_to(prepared_dir).as_posix()
        blob_name = f'air_quality/{relative}'

        blob = bucket.blob(blob_name)
        blob.upload_from_filename(str(local_path))
        print(f'  Uploaded: gs://{BUCKET_NAME}/{blob_name}')

    print(f'All files uploaded to gs://{BUCKET_NAME}/air_quality/')


if __name__ == '__main__':
    upload_prepared_data()
    print('Done.')
