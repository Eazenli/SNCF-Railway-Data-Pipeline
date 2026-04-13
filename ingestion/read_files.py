import polars as pl
from pathlib import Path
from io import BytesIO
import boto3

BASE_DIR = Path(__file__).resolve().parent.parent


def get_all_files_path_local(phase: str, date_str: str) -> list:
    """
    read files' local path
    """
    base_dir = BASE_DIR / "data" / phase / f"date={date_str}"

    if not base_dir.exists():
        raise FileNotFoundError(f"No file found in: {base_dir}")

    parquet_files_path = list(base_dir.glob("*.parquet"))

    if not parquet_files_path:
        raise FileNotFoundError(
            f"No file found in : {base_dir}")
    return parquet_files_path


def read_all_parquets(
        phase: str,
        date_str: str,
        storage: str = "local",
        bucket: str | None = None) -> dict[str, pl.DataFrame]:
    """
    Read Parquet files with Polars and regroup them into a dictionary.
    """
    dataframes = {}

    if storage == "local":
        all_files_path = get_all_files_path_local(phase, date_str)

        for file_path in all_files_path:
            df = pl.read_parquet(file_path)
            dataframes[file_path.stem] = df
        return dataframes

    if storage == "s3":
        if bucket is None:
            raise ValueError("Bucket must be provided when storage is S3")

        client = boto3.client("s3")
        prefix = f"{phase}/date={date_str}"

        r = client.list_objects_v2(Bucket=bucket, Prefix=prefix)
        contents = r.get("Contents", [])

        parquet_keys = [obj["Key"]
                        for obj in contents if obj["Key"].endswith(".parquet")]

        if not parquet_keys:
            raise FileNotFoundError(
                f"No parquet file found in s3//{bucket}/{prefix}")

        for key in parquet_keys:
            object = client.get_object(Bucket=bucket, Key=key)
            file = object["Body"].read()
            df = pl.read_parquet(BytesIO(file))
            dataframes[Path(key).stem] = df

        return dataframes
    raise ValueError("Storage must be either 'local' or 's3'")
