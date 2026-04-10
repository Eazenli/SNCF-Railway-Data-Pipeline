import argparse

from ingestion.add_metadata import generate_metadata
from ingestion.read_files import read_all_parquets
from ingestion.write_files import write_parquet_file
from src.bronze.bronze_validator import Validator
from src.silver.silver_transform import transform_silver
from src.silver.silver_join import build_silver_joined_tables
from src.gold.gold_transform import transform_gold


def run_pipeline(date_str: str, if_exisits: str) -> None:

    dfs_bronze = read_all_parquets("bronze", date_str=date_str)
    validator = Validator(phase="bronze", date_str=date_str)
    schema_errors = validator.check_columns_and_schema()
    null_errors = validator.check_null_values()
    if not schema_errors:
        print("No errors for columns and types.")
    else:
        raise ValueError(
            "Schema validation failed:\n" "\n".join(schema_errors))
    if not null_errors:
        print("No null values present in dataset.")
    else:
        print("Warning: Null values detected:\n" + "\n".join(null_errors))

    generate_metadata(phase="bronze", date_str=date_str, if_exists=if_exisits)

    dfs_silver = transform_silver(dfs=dfs_bronze)
    dfs_silver = build_silver_joined_tables(dfs=dfs_silver)
    write_parquet_file(
        dfs=dfs_silver,
        phase="silver",
        date_str=date_str,
        if_exists=if_exisits)
    generate_metadata(phase="silver", date_str=date_str, if_exists=if_exisits)

    dfs_gold = transform_gold(dfs=dfs_silver)
    write_parquet_file(
        dfs=dfs_gold,
        phase="gold",
        date_str=date_str, if_exists=if_exisits)
    generate_metadata(phase="gold", date_str=date_str, if_exists=if_exisits)


if __name__ == "__main__":

    parser = argparse.ArgumentParser()
    parser.add_argument("--date", required=True, type=str,
                        help="Ingestion date with format YYYY-MM-DD")
    parser.add_argument("--if_exists", default="fail",
                        choices=["fail", "skip", "overwrite"],
                        help="Behavoir if output already exists")
    args = parser.parse_args()

    run_pipeline(date_str=args.date, if_exisits=args.if_exists)
