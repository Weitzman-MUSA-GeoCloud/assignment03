"""
    Script to re-upload prepared data to GCS
    using hive-partitioned folder structure.

    This script takes the same prepared files from Part 2 and uploads them
    to GCS with a hive-partitioned directory layout.
    Instead of flat files like:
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
        - Parts 1-3 should be complete (data already prepared
          and uploaded once).

    Usage:
        python scripts/05_upload_to_gcs.py
"""
import pathlib
import os

from google.cloud import storage

from dotenv import load_dotenv
load_dotenv()

DATA_DIR = pathlib.Path(__file__).parent.parent / 'data' / 'prepared'

CREDENTIALS = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
BUCKET_NAME = os.getenv("DATA_LAKE_BUCKET")


def upload_with_hive_partitioning():
    """
    Upload prepared hourly data to GCS with hive-partitioned
    folder structure.

    For each date's prepared files, upload them to GCS with the following
    folder structure:
        gs://<bucket>/air_quality/hourly/csv/airnow_date=2024-07-01/data.csv
        gs://<bucket>/air_quality/hourly/jsonl/airnow_date=2024-07-01/data.jsonl
        gs://<bucket>/air_quality/hourly/parquet/airnow_date=2024-07-01/data.parquet

    The site locations files don't need hive partitioning (they're not
    date-partitioned), so you can re-upload them as-is or skip them.
    """
    def list_scan_dir(path):
        tree = {}

        for entry in os.scandir(path):
            if entry.is_dir():
                tree[entry.name] = list_scan_dir(entry.path)
            else:
                tree.setdefault("files", []).append(entry.path)
        return tree

    def get_blob_names(tree):

        blob_names = []

        files = tree['hourly']['files']
        for file in files:

            path_items = file.split("\\")
            file_items = path_items[-1].split(".")
            date = file_items[-2]
            extension = file_items[-1]

            path_1 = "air_quality"
            path_2 = "hourly"
            path_3 = extension
            path_4 = "airnow_date=" + date
            path_5 = "data." + extension

            blob_name = "/".join([path_1, path_2, path_3, path_4, path_5])
            blob_names.append([file, blob_name])

        return blob_names

    def upload_items(files, bucket):
        # Upload files in the current directory
        for file in files:
            path = file[0]
            blob_name = file[1]   # noqa

            print(blob_name)

            blob = bucket.blob(blob_name)

            with open(path, "rb") as f:
                blob.upload_from_file(f)

    storage_client = storage.Client()
    bucket = storage_client.bucket(bucket_name=BUCKET_NAME)

    file_tree = list_scan_dir(path=DATA_DIR)
    blob_names = get_blob_names(tree=file_tree)
    upload_items(files=blob_names, bucket=bucket)


if __name__ == '__main__':
    upload_with_hive_partitioning()
    print('Done.')
