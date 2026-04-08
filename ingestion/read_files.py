import polars as pl
from pathlib import Path


def get_all_files_path(phase: str, date_str: str) -> list:
    """
    read files local path
    """
    BASE_DIR = Path(__file__).resolve().parent
    base_dir = BASE_DIR / "data" / phase / f"date={date_str}"

    if not base_dir.exists():
        raise FileNotFoundError(f"No file found in: {base_dir}")

    parquet_files_path = list(base_dir.glob("*.parquet"))

    if not parquet_files_path:
        raise FileNotFoundError(
            f"No file found in : {base_dir}")
    return parquet_files_path


def read_all_parquets(phase: str, date_str: str) -> dict[str, pl.DataFrame]:
    """
    Read Parquet files with Polars and regroup them into a dictionary.
    """

    dataframes = {}
    all_files_path = get_all_files_path(phase, date_str)

    for file_path in all_files_path:
        df = pl.read_parquet(file_path)
        dataframes[file_path.stem] = df

    return dataframes
