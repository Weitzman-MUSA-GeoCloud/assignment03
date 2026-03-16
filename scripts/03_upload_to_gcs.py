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


DATA_DIR = pathlib.Path(__file__).parent.parent / 'data'

BUCKET_NAME = 'musa5090-s26-yanyang-data'
PROJECT_ID = 'musageocloud'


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

    # 创建 bucket（如果不存在）
    bucket = client.bucket(BUCKET_NAME)
    if not bucket.exists():
        bucket = client.create_bucket(BUCKET_NAME, location='US')
        print(f'Bucket {BUCKET_NAME} created.')
    else:
        print(f'Bucket {BUCKET_NAME} already exists.')

    # 上传 data/prepared/ 下所有文件
    prepared_dir = DATA_DIR / 'prepared'
    files = list(prepared_dir.rglob('*'))
    files = [f for f in files if f.is_file()]

    for local_path in files:
        # 把本地路径转成 GCS 路径
        # 例如：data/prepared/hourly/2024-07-01.csv -> air_quality/hourly/2024-07-01.csv
        relative = local_path.relative_to(prepared_dir)
        gcs_path = f'air_quality/{relative.as_posix()}'

        blob = bucket.blob(gcs_path)
        blob.upload_from_filename(str(local_path))
        print(f'  Uploaded: {gcs_path}')


if __name__ == '__main__':
    upload_prepared_data()
    print('Done.')
