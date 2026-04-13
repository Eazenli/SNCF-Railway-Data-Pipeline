import polars as pl
import json
from pathlib import Path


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


def load_source_schema() -> dict:
    schema_path = Path(__file__).resolve().parent / "source_schema.json"

    if not schema_path.exists():
        raise FileNotFoundError(
            f"Schema file in JSON not found: {schema_path}")
    with open(schema_path, "r", encoding="utf-8") as f:
        return json.load(f)


class Validator:

    def __init__(
            self,
            dfs: dict[str, pl.DataFrame],
            date_str: str):
        self.dfs = dfs
        self.schema_all = load_source_schema()
        self.date_str = date_str

    def check_columns_and_schema(self) -> list[str]:
        errors = []

        for file_name, df in self.dfs.items():
            dataset_schema = self.schema_all.get(file_name)

            if dataset_schema is None:
                errors.append(f"No schema found for {file_name}")
                continue

            df_columns = set(df.columns)
            expected_columns = set(dataset_schema.keys())

            columns_missed = [
                col for col in expected_columns if col not in df_columns]
            columns_extra = [
                col for col in df_columns if col not in expected_columns]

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

        return errors

    def check_null_values(self) -> list[str]:
        errors = []

        for file_name, df in self.dfs.items():
            dataset_schema = self.schema_all.get(file_name)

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

        return errors
