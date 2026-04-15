import polars as pl
import json
import os
from ingestion.read_files import read_all_parquets


def write_to_sql(dfs: dict[str, pl.DataFrame]):
    connection = os.environ["DATABASE_URL"]

    for file_name, df in dfs.items():
        table_name = file_name.replace("-", "_")
        print(f"\nTable: {table_name}")
        print(df.schema)
        for col, dtype in df.schema.items():
            if isinstance(dtype, pl.List):
                print(f"Converting column {col} from List to JSON string")
                df = df.with_columns(
                    pl.col(col).map_elements(
                        lambda x: json.dumps(
                            x.to_list()) if x is not None else None,
                        return_dtype=pl.String,
                    ).alias(col)
                )

        df.write_database(
            table_name=table_name,
            connection=connection,
            if_table_exists="replace",
            engine="sqlalchemy"
        )
        print(f"{table_name} is written to PostgreSQL")
        print("-"*50)


if __name__ == "__main__":
    dfs_gold = read_all_parquets(
        phase="gold", date_str="2026-03-31", storage="s3", bucket="sncf-data-pipeline-tf")
    write_to_sql(dfs=dfs_gold)
