"""
    Stretch challenge: Upload merged hourly + site location data to GCS.

    This script uploads the denormalized (merged) files produced by
    06_prepare.py to GCS with a hive-partitioned folder structure.

    Prerequisites:
        - Run `gcloud auth application-default login` to authenticate.
        - Part 6 prepare script (06_prepare.py) should be complete.

    Usage:
        python scripts/06_upload_to_gcs.py
"""

import pathlib
import re
from google.cloud import storage


DATA_DIR = pathlib.Path(__file__).parent.parent / 'data'
MERGED_DIR = DATA_DIR / 'prepared' / 'hourly_with_sites'

BUCKET_NAME = 'assignment3-jasonfan-data'
GCS_PREFIX = 'air_quality/hourly_with_sites'

DATE_RE = re.compile(r'^(\d{4}-\d{2}-\d{2})\.(csv|jsonl|geoparquet)$')

EXT_TO_FOLDER = {
    'csv': 'csv',
    'jsonl': 'jsonl',
    'geoparquet': 'geoparquet',
}


def upload_merged_data():
    """Upload merged hourly data to GCS with hive-partitioned folder structure."""
    client = storage.Client()
    bucket = client.bucket(BUCKET_NAME)

    for f in sorted(MERGED_DIR.glob('*')):
        if not f.is_file():
            continue
        m = DATE_RE.match(f.name)
        if not m:
            continue
        date_str, ext = m.group(1), m.group(2)
        folder = EXT_TO_FOLDER[ext]
        blob_name = (
            f'{GCS_PREFIX}/{folder}/airnow_date={date_str}/data.{ext}'
        )
        blob = bucket.blob(blob_name)
        local_size = f.stat().st_size
        if blob.exists() and (blob.reload() or blob.size == local_size):
            print(f'  skip     {blob_name}')
            continue
        # Resumable, chunked upload for large files; generous timeout.
        blob.chunk_size = 8 * 1024 * 1024  # 8 MiB
        blob.upload_from_filename(str(f), timeout=600)
        print(f'  uploaded {blob_name}')


if __name__ == '__main__':
    upload_merged_data()
    print('Done.')
