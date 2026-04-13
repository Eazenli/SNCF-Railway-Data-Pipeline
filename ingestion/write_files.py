from pathlib import Path
import polars as pl
from io import BytesIO
import boto3


def write_parquet_file(
        dfs: dict[str, pl.DataFrame],
        phase: str,
        date_str: str,
        base_dir="data/",
        if_exists: str = "fail",
        storage: str = "local",
        bucket: str | None = None):

    valid_mode = {"fail", "skip", "overwrite"}
    if if_exists not in valid_mode:
        raise ValueError(
            f"if_exists must be one of {valid_mode}, but got {if_exists}.")
    # --- Local filesystem as storage solution ---
    if storage == "local":
        new_dir = Path(base_dir) / phase / f"date={date_str}"
        new_dir.mkdir(parents=True, exist_ok=True)

        for file_name, df in dfs.items():
            if df.is_empty():
                continue

            file_path = new_dir / f"{phase}_{file_name}.parquet"

            if file_path.exists():
                if if_exists == "fail":
                    raise FileExistsError(
                        f"Output already exists: {file_path}.")
                if if_exists == "skip":
                    print(f"Skipping existing file: {file_path}...")
                    continue
                if if_exists == "overwrite":
                    df.write_parquet(file_path)
                    print(f"Overwriting existing file: {file_path}")
                    print("-"*50)
            else:
                df.write_parquet(file_path)
                print(f"file {file_name} is written in {file_path}.")
                print("-"*50)
        return

    # --- S3 sotrage ---
    if storage == "s3":
        if bucket is None:
            raise ValueError("Bucket must be provided if storage is S3")

        client = boto3.client("s3")
        prefix = f"{phase}/date={date_str}"

        for file_name, df in dfs.items():
            if df.is_empty():
                continue

            key = f"{prefix}/{phase}_{file_name}.parquet"
            exists = False
            try:
                client.head_object(Bukect=bucket, Key=key)
                exists = True
            except Exception:
                exists = False

            if exists:
                if if_exists == "fail":
                    raise FileExistsError(
                        f"Output already exists: s3://{bucket}/{key}")
                if if_exists == "skip":
                    print(f"Skipping existing file: s3://{bucket}/{key}...")
                    continue
                if if_exists == "overwrite":
                    buffer = BytesIO()
                    df.write_parquet(buffer)
                    buffer.seek(0)

                    client.put_object(
                        Bucket=bucket,
                        Key=key,
                        Body=buffer.getvalue())
                    print(
                        f"file {file_name} Overwriting existing file: s3://{bucket}/{key}")
                    print("-"*50)
            else:
                buffer = BytesIO()
                df.write_parquet(buffer)
                buffer.seek(0)

                client.put_object(
                    Bucket=bucket,
                    Key=key,
                    Body=buffer.getvalue())
                print(f"file {file_name} is written in s3://{bucket}/{key}.")
                print("-"*50)
        return
    raise ValueError(
        "Storage for parquet files must be either 'local' or 's3'")
