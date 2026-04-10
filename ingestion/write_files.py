from pathlib import Path
import polars as pl


def write_parquet_file(
        dfs: dict[str, pl.DataFrame],
        phase: str,
        date_str: str,
        base_dir="data/",
        if_exists: str = "fail"):
    new_dir = Path(base_dir) / phase / f"date={date_str}"
    new_dir.mkdir(parents=True, exist_ok=True)

    valid_mode = {"fail", "skip", "overwrite"}
    if if_exists not in valid_mode:
        raise ValueError(
            f"if_exists must be one of {valid_mode}, but got {if_exists}.")

    for file_name, df in dfs.items():
        if df.is_empty():
            continue
        file_path = new_dir / f"{phase}_{file_name}.parquet"
        if file_path.exists():
            if if_exists == "fail":
                raise FileExistsError(f"Output already exists: {file_path}.")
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
