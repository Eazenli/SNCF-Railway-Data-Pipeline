import argparse

from ingestion.add_metadata import generate_metadata
from ingestion.read_files import read_all_parquets
from ingestion.write_files import write_parquet_file
from src.bronze.bronze_validator import Validator
from src.silver.silver_transform import transform_silver
# from silver.gold_transform import transform_gold


def run_pipeline(date_str: str) -> None:

    generate_metadata(phase="bronze", date_str=date_str)
    dfs_bronze = read_all_parquets("bronze", date_str=date_str)
    validator = Validator(phase="bronze", date_str=date_str)
    schema_errors = validator.check_columns_and_schema()
    null_errors = validator.check_null_values()
    validation_errors = schema_errors + null_errors
    if validation_errors:
        errors = "\n".join(validation_errors)
        raise ValueError(f"Bronze validation failed:\n{errors}")

    dfs_silver = transform_silver(dfs=dfs_bronze)
    write_parquet_file(dfs=dfs_silver, phase="silver", date_str=date_str)
    generate_metadata(phase="silver", date_str=date_str)

    # dfs_gold = transform_gold(dfs=dfs_silver)
    # write_parquet_file(dfs=dfs_gold, phase="gold", date_str=date_str)
    # generate_metadata(phase="gold", date_str=date_str)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", required=True, type=str,
                        help="Ingestion date with format YYYY-MM-DD")
    args = parser.parse_args()

    run_pipeline(date_str=args.a)
