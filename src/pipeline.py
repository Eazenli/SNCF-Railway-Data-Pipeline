from ingestion.add_metadata import generate_metadata
from ingestion.read_files import read_all_parquets
from ingestion.write_files import write_parquet_file
from src.bronze.bronze_validator import Validator
from src.silver.silver_transform import transform_silver
# from silver.gold_transform import transform_gold


def run_pipeline(date_str: str):

    generate_metadata(phase="bronze", date_str=date_str)
    dfs_bronze = read_all_parquets("bronze", date_str=date_str)
    validator = Validator(phase="bronze", date_str=date_str)
    validator.check_columns_and_schema()
    validator.check_null_values()

    dfs_silver = transform_silver(dfs=dfs_bronze)
    write_parquet_file(dfs=dfs_silver, phase="silver", date_str=date_str)
    generate_metadata(phase="silver", date_str=date_str)

    # dfs_gold = transform_gold(dfs=dfs_silver)
    # write_parquet_file(dfs=dfs_gold, phase="gold", date_str=date_str)
    # generate_metadata(phase="gold", date_str=date_str)


if __name__ == "__main__":
    run_pipeline(date_str="2026-03-31")
