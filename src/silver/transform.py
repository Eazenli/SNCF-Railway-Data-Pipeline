import polars as pl
from utils.read_files import get_all_files_path, read_all_parquets

all_file_path = get_all_files_path("bronze", "2026-03-31")
dfs = read_all_parquets("bronze", "2026-03-31")


def transform_data(df: pl.DataFrame) -> pl.DataFrame:
    for file_path in all_file_path:
        file_name = file_path.stem

        if file_name == "frequentation-gares":
            df = dfs[file_name]
            df_columns = df.rename(lambda col: col.replace(" ", ""))
            cols = [
                "nom_gare",
                "code_uic_complet",
                "code_postal",
                "total_voyageurs_non_voyageurs_2024",
                "total_voyageurs_non_voyageurs_2023",
                "total_voyageurs_non_voyageurs_2022",
                "total_voyageurs_non_voyageurs_2021",
                "total_voyageurs_non_voyageurs_2020",
                "total_voyageurs_non_voyageurs_2019",
                "total_voyageurs_non_voyageurs_2018",
                "total_voyageurs_non_voyageurs_2017",
                "total_voyageurs_non_voyageurs_2016",
                "total_voyageurs_non_voyageurs_2015"
            ]
            if cols in df_columns:
                df = df.filter(pl.col(cols))
