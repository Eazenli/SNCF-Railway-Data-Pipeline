import polars as pl
from shapely import wkb
# from utils.read_files import get_all_files_path, read_all_parquets, write_parquet_file

# all_file_path = get_all_files_path("bronze", "2026-03-31")
# dfs = read_all_parquets("bronze", "2026-03-31")


def transform_silver(dfs: dict[str, pl.DataFrame]) -> dict[str, pl.DataFrame]:
    transformed_dfs = {}

    for file_name, df in dfs.items():
        df = df.rename(lambda col: col.replace(" ", ""))

        if file_name == "frequentation-gares":
            df = dfs[file_name]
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
            df = (
                df.select(cols)
                .unique()
                .rename({"code_uic_complet": "code_uic"})
                .unpivot(
                    on=[col for col in dfs["frequentation-gares"]
                        .columns if col.startswith("total_voyageurs_non_")],
                    index=["nom_gare", "code_uic", "code_postal"],
                    variable_name="annee",
                    value_name="total_frequentation"
                )
                .with_columns(
                    pl.col("nom_gare").str.to_titlecase(),
                    pl.col("annee")
                    .str.split("_").list.get(-1).str.strptime(pl.Date, "%Y").alias("annee")
                )
            )

        elif file_name == "gares-de-voyageurs":
            cols = [
                "nom",
                "position_geographique",
                "codeinsee",
                "codes_uic"
            ]
            df = (
                df.select(cols)
                .unique()
                .rename(
                    {
                        "nom": "nom_gare",
                        "codeinsee": "code_insee",
                        "codes_uic": "code_uic"
                    }
                ).with_columns(
                    pl.col("nom_gare").str.to_titlecase(),
                    pl.col("position_geographique").map_elements(
                        lambda i: [
                            wkb.loads(i).y, wkb.loads(i).x
                        ] if i is not None else None,
                        return_dtype=pl.List(pl.Float64)
                    ).alias("position_geographique")
                )
            )

        elif file_name == "regularite-mensuelle-tgv-aqst":
            df = (
                df.unique()
                .drop([col for col in df.columns if "commentaire" in col.lower()])
                .with_columns(pl.col(["gare_depart", "gare_arrivee"]).str.to_titlecase())
            )

        elif file_name == "regularite-mensuelle-intercites":
            df = (
                df.unique()
                .rename(
                    {
                        "depart": "gare_depart",
                        "arrivee": "gare_arrivee",
                    }
                )
                .with_columns(pl.col(["gare_depart", "gare_arrivee"]).str.to_titlecase())
            )

        elif file_name == "regularite-mensuelle-ter":
            df = (
                df.unique()
                .drop([c for c in df.columns if "commentaire" in c.lower()])
            )

        transformed_dfs[file_name] = df

    return transformed_dfs
