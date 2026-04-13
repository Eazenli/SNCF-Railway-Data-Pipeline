import polars as pl
import json
import boto3
from pathlib import Path
from .read_files import read_all_parquets


def generate_metadata(
        phase: str,
        date_str: str,
        if_exists: str = "fail",
        storage: str = "local",
        bucket: str | None = None):

    valid_mode = {"fail", "skip", "overwrite"}
    if if_exists not in valid_mode:
        raise ValueError(
            f"if_exists must be one of {valid_mode}, but got {if_exists}.")

    # --- Read the dfs ---
    dfs = read_all_parquets(
        phase=phase,
        date_str=date_str,
        storage=storage,
        bucket=bucket
    )

    for file_name, df in dfs.items():
        metadata = {
            "source": "ressources.data.sncf.com",
            "file_name": file_name,
            "ingestion_date": date_str,
            "rows": df.height,
            "columns": len(df.columns),
            "schema": {
                col: str(dtype) for col, dtype in zip(df.columns, df.dtypes)
            },
        }

        # --- LOCAL ---
        if storage == "local":

            base_dir = Path("data") / phase / f"date={date_str}"
            metadata_dir = base_dir / "metadata"
            metadata_dir.mkdir(parents=True, exist_ok=True)

            metadata_file = metadata_dir / f"metadata_{file_name}.json"

            if metadata_file.exists():
                if if_exists == "fail":
                    raise FileExistsError(
                        f"Output already exists: {metadata_dir}.")
                if if_exists == "skip":
                    print(f"Skipping existing file: {metadata_dir}...")
                    continue

                if if_exists == "overwrite":
                    print(f"Overwriting existing file: {metadata_dir}")

            with open(metadata_file, "w") as f:
                json.dump(metadata, f, indent=2)

            print(
                f"metadata for file {file_name} in phase {phase} is generated.")
            print("-"*50)

        # --- S3 ---
        elif storage == "s3":
            if bucket is None:
                raise ValueError("Bucket must be provided if storage is S3")

            client = boto3.client("s3")
            prefix = f"{phase}/date={date_str}/metadata"
            key = f"{prefix}/metadata_{file_name}.json"

            exists = False
            try:
                client.head_object(Bucket=bucket, Key=key)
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
                    print(f"Overwriting existing file: s3://{bucket}/{key}")

            json_bytes = json.dumps(metadata, indent=2).encode("utf-8")

            client.put_object(
                Bucket=bucket,
                Key=key,
                Body=json_bytes,
                ContentType="application/json")
            print(
                f"Metadata for file {file_name} is written in s3://{bucket}/{key}")
            print("-"*50)
        else:
            raise ValueError(
                "Storage for metadata must be either 'local' or 's3'")


if __name__ == "__main__":
    generate_metadata(
        phase="bronze",
        date_str="2026-03-31",
        storage="local"
    )
