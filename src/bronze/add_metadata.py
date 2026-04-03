import polars as pl
import json
from datetime import datetime
from utils.read_files import get_all_files_path


def create_and_load_metadata(phase: str, date: datetime) -> list[dict]:

    date_str = date.strftime("%Y-%m-%d")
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

        with open(metadata_file, "w") as f:
            if metadata:
                json.dump(metadata, f, indent=2)

        print(f"metadata for file {file_path.name} generated.")


if __name__ == "__main__":
    create_and_load_metadata(
        phase="bronze",
        date=datetime.now()
    )
