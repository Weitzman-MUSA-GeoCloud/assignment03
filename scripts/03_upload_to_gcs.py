"""Upload prepared AirNow files to Google Cloud Storage."""

import pathlib

from google.cloud import storage


DATA_DIR = pathlib.Path(__file__).parent.parent / 'data'
PREPARED_DIR = DATA_DIR / 'prepared'
HOURLY_PREPARED_DIR = PREPARED_DIR / 'hourly'
SITES_PREPARED_DIR = PREPARED_DIR / 'sites'

PROJECT_ID = 'musa5090-assignment3'
BUCKET_NAME = 'musa5090-s26-sereinx11-data'


def require_folder(folder_path):
    """Raise a clear error if a prepared data folder is missing."""
    if not folder_path.exists():
        raise FileNotFoundError(f'Expected prepared folder is missing: {folder_path}')
    if not folder_path.is_dir():
        raise NotADirectoryError(f'Expected a prepared folder, but found a file: {folder_path}')


def upload_file(bucket, local_path, destination_blob_name):
    """Upload one local file to a GCS object."""
    gcs_uri = f'gs://{bucket.name}/{destination_blob_name}'
    print(f'Uploading {local_path} -> {gcs_uri}')
    blob = bucket.blob(destination_blob_name)
    blob.upload_from_filename(str(local_path))


def upload_folder(bucket, local_folder, destination_prefix):
    """Upload all files in a local folder to a GCS prefix."""
    require_folder(local_folder)

    local_files = sorted(path for path in local_folder.iterdir() if path.is_file())
    if not local_files:
        raise FileNotFoundError(f'No prepared files found in: {local_folder}')

    for local_path in local_files:
        destination_blob_name = f'{destination_prefix}/{local_path.name}'
        upload_file(bucket, local_path, destination_blob_name)


def upload_prepared_data():
    """Upload hourly and site-location prepared files to GCS."""
    client = storage.Client(project=PROJECT_ID)
    bucket = client.bucket(BUCKET_NAME)

    print('Uploading hourly prepared files...')
    upload_folder(bucket, HOURLY_PREPARED_DIR, 'air_quality/hourly')

    print('Uploading site location prepared files...')
    upload_folder(bucket, SITES_PREPARED_DIR, 'air_quality/sites')


def main():
    upload_prepared_data()


if __name__ == '__main__':
    main()
    print('Done.')
