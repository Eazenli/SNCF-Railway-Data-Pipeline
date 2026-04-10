import polars as pl
from shapely import wkb
from ingestion.read_files import read_all_parquets
from ingestion.write_files import write_parquet_file
from ingestion.add_metadata import generate_metadata


def transform_silver(dfs: dict[str, pl.DataFrame]) -> dict[str, pl.DataFrame]:
    transformed_dfs = {}

    measure_cols = [
        "nb_train_prevu",
        "nb_train_ayant_circule",
        "nb_annulation",
        "nb_train_retard_arrivee",
        "taux_de_regularite",
    ]

    for file_name, df in dfs.items():
        df = df.rename(lambda col: col.replace(" ", ""))

        if file_name == "frequentation-gares":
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
                    on=[col for col in df.columns if col.startswith(
                        "total_voyageurs_non_")],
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
                            (p := wkb.loads(i)).y, p.x]if i is not None else None,
                        return_dtype=pl.List(pl.Float64)
                    ).alias("position_geographique")
                ).with_columns(
                    pl.col("code_uic").str.split(";")
                ).explode("code_uic")
            )
        # --- Train ---
        elif file_name == "regularite-mensuelle-tgv-aqst":
            cols = [
                "date",
                "service",
                "gare_depart",
                "gare_arrivee",
                "nb_train_prevu",
                "nb_annulation",
                "nb_train_retard_arrivee",
            ]
            df = (
                df.select(cols)
                .unique()
                .with_columns(
                    pl.col(["gare_depart", "gare_arrivee"]).str.to_titlecase(),
                    (pl.col("nb_train_prevu") - pl.col("nb_annulation")).alias("nb_train_ayant_circule"))
            ).with_columns(
                pl.when(pl.col("nb_train_ayant_circule") > 0)
                .then(
                    (
                        1
                        - (
                            pl.col("nb_train_retard_arrivee")
                            / pl.col("nb_train_ayant_circule")
                        )
                    ) * 100
                )
                .otherwise(None)
                .alias("taux_de_regularite"),
                pl.lit("TGV").alias("type_train")
            ).filter(
                ~pl.all_horizontal(
                    [pl.col(col).is_null() for col in measure_cols]
                ),
                pl.col("gare_depart") != "0",
                pl.col("gare_arrivee") != "0"
            )

        elif file_name == "regularite-mensuelle-intercites":
            df = (
                df.unique()
                .drop(pl.col("nombre_de_trains_a_l_heure_pour_un_train_en_retard_a_l_arrivee"))
                .rename(
                    {
                        "depart": "gare_depart",
                        "arrivee": "gare_arrivee",
                        "nombre_de_trains_programmes": "nb_train_prevu",
                        "nombre_de_trains_ayant_circule": "nb_train_ayant_circule",
                        "nombre_de_trains_annules": "nb_annulation",
                        "nombre_de_trains_en_retard_a_l_arrivee": "nb_train_retard_arrivee"
                    }
                )
                .with_columns(
                    pl.col(["gare_depart", "gare_arrivee"]).str.to_titlecase(),
                    pl.lit("Intercites").alias("type_train"),
                    pl.lit("National").alias("service")
                )
            ).filter(
                ~pl.all_horizontal(
                    [pl.col(col).is_null() for col in measure_cols]
                ),
                pl.col("gare_depart") != "0",
                pl.col("gare_arrivee") != "0"
            )

        elif file_name == "regularite-mensuelle-ter":
            df = (
                df.unique()
                .rename(
                    {
                        "nombre_de_trains_programmes": "nb_train_prevu",
                        "nombre_de_trains_ayant_circule": "nb_train_ayant_circule",
                        "nombre_de_trains_annules": "nb_annulation",
                        "nombre_de_trains_en_retard_a_l_arrivee": "nb_train_retard_arrivee"
                    }
                )
                .drop(
                    [c for c in df.columns if "commentaire" in c.lower()]
                    + ["nombre_de_trains_a_l_heure_pour_un_train_en_retard_a_l_arrivee"]
                ).with_columns(
                    pl.lit("TER").alias("type_train"))
            ).filter(
                ~pl.all_horizontal(
                    [pl.col(col).is_null() for col in measure_cols]
                )
            )

        transformed_dfs[file_name] = df

    return transformed_dfs


if __name__ == "__main__":
    dfs_bronze = read_all_parquets(phase="bronze", date_str="2026-03-31")
    dfs_silver = transform_silver(dfs=dfs_bronze)
    write_parquet_file(
        dfs=dfs_silver,
        phase="silver",
        date_str="2026-03-31",
        if_exists="overwrite")
    generate_metadata(
        phase="silver",
        date_str="2026-03-31",
        if_exists="overwrite")
