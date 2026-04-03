from pathlib import Path
import polars as pl


def write_parquet_file(dfs: dict[str, pl.DataFrame], phase: str,  date: str, base_dir="data/"):
    new_dir = Path(base_dir) / phase / date
    new_dir.mkdir(parent=True, exist_ok=True)

    for file_name, df in dfs.items():
        if df.is_empty():
            continue
        file_path = new_dir / f"{file_name}.parquet"
        if file_path.exists():
            print(f"File already exists: {file_path}")
        df.write_parquet(file_path)
