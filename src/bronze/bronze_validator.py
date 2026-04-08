import polars as pl
from pathlib import Path
import json

from ingestion.read_files import get_all_files_path, read_all_parquets


def map_json_polars_type(schema_json: dict) -> pl.DataType:

    json_to_pl_format = {
        "string": pl.String,
        "date": pl.Date,
        "number": pl.Float64,
        "integer": pl.Int64,
        "boolean": pl.Boolean
    }
    type_json = schema_json["type"]

    if type_json == "string" and schema_json.get("format") == "date":
        return pl.Date

    # for "position géographique"
    if type_json == "array":
        item_type = schema_json["items"]["type"]
        return pl.List(json_to_pl_format[item_type])

    return json_to_pl_format[type_json]


class Validator:

    def __init__(self, phase: str, date_str: str):
        self.phase = phase
        self.date_str = date_str

        base_dir = Path(__file__).resolve().parent
        source_schema_path = base_dir / "source_schema.json"

        with open(source_schema_path, "r", encoding="utf-8") as f:
            self.schema_all = json.load(f)

        self.files_path = get_all_files_path(self.phase, self.date_str)
        self.dfs = read_all_parquets(self.phase, self.date_str)

    def check_columns_and_schema(self) -> list[str]:
        errors = []

        for file_path in self.files_path:
            file_name = file_path.stem
            dataset_schema = self.schema_all.get(file_name)
            df = self.dfs[file_name]

            if dataset_schema is None:
                errors.append(f"No schema found for {file_name}")
                continue

            df_columns = df.columns
            expected_columns = dataset_schema.keys()

            columns_missed = [
                col for col in expected_columns not in df_columns]
            columns_extra = [col for col in df_columns not in expected_columns]

            if columns_missed:
                errors.append(
                    f"Missing columns: {columns_missed} for {file_name}")
            if columns_extra:
                errors.append(
                    f"Extra columns: {columns_extra} for {file_name}")

            for col_name, col_schema in dataset_schema.items():
                if col_name not in df.columns:
                    continue

                expected_type = map_json_polars_type(col_schema)
                actual_type = df.schema[col_name]

                # "position_geographique" is in Well Known Binary in parquet
                if col_name == "position_geographique":
                    if actual_type not in [pl.Binary, expected_type]:
                        errors.append(
                            f"{col_name} in file {file_name} is in wrong type: {actual_type}")
                else:
                    if actual_type != expected_type:
                        errors.append(
                            f"Wrong type for {col_name} in {file_name}: expected {expected_type}, got {actual_type}"
                        )

        if not errors:
            print("No errors for columns and types.")
        else:
            for err in errors:
                print(err)

        return errors

    def check_null_values(self) -> list[str]:
        """
        Check the null values present in non-null columns 
        """
        errors = []

        for file_path in self.files_path:
            file_name = file_path.stem
            dataset_schema = self.schema_all.get(file_name)
            df = self.dfs[file_name]

            if dataset_schema is None:
                errors.append(f"No schema found for {file_name}")
                continue

            for col_name, col_schema in dataset_schema.items():
                if col_name not in df.columns:
                    continue

                nullable = col_schema["nullable"]

                if not nullable:
                    null_count = df.select(
                        pl.col(col_name).is_null().sum()).item()

                    if null_count > 0:
                        errors.append(
                            f"Null values in {file_name} - column '{col_name}': {null_count}"
                        )
        if not errors:
            print("No null values present in dataset.")
        else:
            for err in errors:
                print(err)

        return errors


if __name__ == "__main__":
    validator = Validator("bronze", "2026-03-31")
    validator.check_columns_and_schema()
    validator.check_null_values()
