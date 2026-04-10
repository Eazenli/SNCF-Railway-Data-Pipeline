import polars as pl
import json
from .read_files import get_all_files_path


def generate_metadata(phase: str, date_str: str, if_exists: str = "fail"):
    valid_mode = {"fail", "skip", "overwrite"}
    if if_exists not in valid_mode:
        raise ValueError(
            f"if_exists must be one of {valid_mode}, but got {if_exists}.")

    files_path = get_all_files_path(phase, date_str)

    for file_path in files_path:
        if not file_path.exists():
            raise FileNotFoundError(f"File not found : {file_path}")

        df = pl.read_parquet(file_path)

        metadata = {
            "source": "ressources.data.sncf.com",
            "file_name": file_path.name,
            "ingestion_date": date_str,
            "rows": df.height,
            "columns": len(df.columns),
            "schema": {col: str(dtype) for col, dtype in zip(df.columns, df.dtypes)}
        }

        metadata_dir = file_path.parent / "metadata"
        metadata_dir.mkdir(exist_ok=True)

        metadata_file = metadata_dir / f"metadata_{file_path.stem}.json"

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
            f"metadata for file {file_path.name} in phase {phase} is generated.")
        print("-"*50)


if __name__ == "__main__":
    generate_metadata(
        phase="bronze",
        date_str="2026-03-31"
    )
