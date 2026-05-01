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
import os

from google.cloud import storage

from dotenv import load_dotenv
load_dotenv()


DATA_DIR = pathlib.Path(__file__).parent.parent / 'data'

path_data = DATA_DIR / "prepared"

credentials = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
bucket_name = os.getenv("DATA_LAKE_BUCKET")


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
    def list_files_scandir(path):
        tree = {}

        with os.scandir(path) as entries:
            for entry in entries:
                if entry.is_dir():
                    tree[entry.name] = list_files_scandir(entry.path)
                else:
                    tree.setdefault("files", []).append(entry.path)

        return tree

    files = list_files_scandir(path_data)

    storage_client = storage.Client()
    bucket = storage_client.bucket(bucket_name=bucket_name)

    def upload_tree(tree, bucket, prefix, current_path=""):
        # Upload files in the current directory
        for file_path in tree.get("files", []):
            file_name = os.path.basename(file_path)
            blob_name = "/".join(filter(None, [prefix, current_path, file_name]))   # noqa
            print(blob_name)
            blob = bucket.blob(blob_name)
            with open(file_path, "rb") as f:
                blob.upload_from_file(f)

        # Recurse into subdirectories
        for dirname, subtree in tree.items():
            if dirname == "files":
                continue
            new_path = f"{current_path}/{dirname}".strip("/")
            upload_tree(subtree, bucket, prefix, new_path)

    upload_tree(files, bucket, prefix="air_quality")


if __name__ == '__main__':
    upload_prepared_data()
    print('Done.')
