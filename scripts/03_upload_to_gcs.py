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
from dotenv import load_dotenv
load_dotenv()


DATA_DIR = pathlib.Path(__file__).parent.parent / 'data'

# TODO: Update this to your bucket name
BUCKET_NAME = 'marqusee-musa-assignment-3-data'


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
    # Upload the downloaded files to cloud storage
    prepared_dir = DATA_DIR / 'prepared'
    storage_client = storage.Client()        # ← add this
    bucket = storage_client.bucket(BUCKET_NAME)  # ← add this
    for file_path in prepared_dir.rglob('*'):
        if file_path.is_file():
            blobname = f'air_quality/{file_path.relative_to(prepared_dir)}'.replace('\\', '/')
            blob = bucket.blob(blobname)
            blob.upload_from_filename(file_path)
            print(f'Uploaded {blobname} to {BUCKET_NAME}')


if __name__ == '__main__':
    upload_prepared_data()
    print('Done.')
