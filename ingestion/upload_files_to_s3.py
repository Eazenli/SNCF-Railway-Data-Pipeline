import boto3
import argparse
from .read_files import get_all_files_path_local


def upload_local_files_to_s3(bucket: str, date_str: str) -> None:
    """
    Upload all local bronze parquet files in S3 bucket created by terraform
    """

    client = boto3.client("s3")
    local_files = get_all_files_path_local(phase="bronze", date_str=date_str)

    if not local_files:
        raise FileNotFoundError(f"Local directory not found: {local_files}")

    s3_prefix = f"bronze/date={date_str}"
    for file_path in local_files:
        key = f"{s3_prefix}/{file_path.name}"

        client.upload_file(
            Filename=str(file_path),
            Bucket=bucket,
            Key=key
        )
        print(f"Upload {file_path.name} to s3//{bucket}/{key}")
        print("-"*50)


if __name__ == "__main__":

    parser = argparse.ArgumentParser()
    parser.add_argument("--date", required=True, type=str,
                        help="Ingestion date with format YYYY-MM-DD")
    parser.add_argument("--bucket", default=None,
                        help="If S3, enter the S3 Bucket name")
    args = parser.parse_args()

    upload_local_files_to_s3(
        bucket=args.bucket,
        date_str=args.date
    )
