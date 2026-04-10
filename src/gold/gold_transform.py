import polars as pl

from ingestion.read_files import read_all_parquets
from ingestion.write_files import write_parquet_file
from ingestion.add_metadata import generate_metadata


def add_features(df: pl.DataFrame, date_col: str = "date") -> pl.DataFrame:
    return df.with_columns(
        pl.col(date_col).dt.year().alias("annee"),
        pl.col(date_col).dt.month().alias("mois"),
        pl.when(pl.col(date_col).dt.month().is_in([12, 1, 2]))
        .then(pl.lit("hiver"))
        .when(pl.col(date_col).dt.month().is_in([3, 4, 5]))
        .then(pl.lit("printemps"))
        .when(pl.col(date_col).dt.month().is_in([6, 7, 8]))
        .then(pl.lit("été"))
        .otherwise(pl.lit("automne"))
        .alias("saison")
    ).with_columns(
        pl.when(pl.col("nb_train_prevu") > 0)
        .then(pl.col("nb_annulation") / pl.col("nb_train_prevu") * 100)
        .otherwise(None)
        .alias("taux_annulation"),
        pl.when(pl.col("taux_de_regularite").is_null()).then(None)
        .when(pl.col("taux_de_regularite") >= 90).then(pl.lit("Excellent"))
        .when(pl.col("taux_de_regularite") >= 80).then(pl.lit("Bon"))
        .when(pl.col("taux_de_regularite") >= 70).then(pl.lit("Moyen"))
        .otherwise(pl.lit("Mauvais"))
        .alias("classe_taux_regularite")
    )


def enrich_regularite(df: pl.DataFrame, date_col: str = "date") -> pl.DataFrame:
    return (
        df.with_columns(
            pl.col(date_col).dt.year().alias("annee"),
            pl.col(date_col).dt.month().alias("mois"),
            pl.col(date_col).dt.quarter().alias("trimestre"),
            pl.col(date_col).dt.strftime("%Y-%m").alias("annee_mois"),
            pl.when(pl.col(date_col).dt.month().is_in([12, 1, 2]))
            .then(pl.lit("hiver"))
            .when(pl.col(date_col).dt.month().is_in([3, 4, 5]))
            .then(pl.lit("printemps"))
            .when(pl.col(date_col).dt.month().is_in([6, 7, 8]))
            .then(pl.lit("été"))
            .otherwise(pl.lit("automne"))
            .alias("saison"),
        ).with_columns(
            pl.when(pl.col("nb_train_prevu") > 0)
            .then(pl.col("nb_annulation") / pl.col("nb_train_prevu") * 100)
            .otherwise(None)
            .alias("taux_annulation"),
            pl.when(pl.col("taux_de_regularite").is_null())
            .then(None)
            .when(pl.col("taux_de_regularite") >= 90)
            .then(pl.lit("Excellent"))
            .when(pl.col("taux_de_regularite") >= 80)
            .then(pl.lit("Bon"))
            .when(pl.col("taux_de_regularite") >= 70)
            .then(pl.lit("Moyen"))
            .otherwise(pl.lit("Mauvais"))
            .alias("classe_taux_regularite"),
        )
    )


def transform_gold(dfs: dict[str, pl.DataFrame], date_col: str = "date") -> dict[str, pl.DataFrame]:
    gold_dfs = {}

    if "silver_regularite_mensuelle_tgv_intercites_joined" in dfs:
        gold_dfs["gold_regularite_mensuelle_tgv_intercites"] = enrich_regularite(
            dfs["silver_regularite_mensuelle_tgv_intercites_joined"], date_col=date_col
        )

    if "silver_regularite_mensuelle_ter" in dfs:
        gold_dfs["silver_regularite_mensuelle_ter"] = enrich_regularite(
            dfs["silver_regularite_mensuelle_ter"], date_col=date_col
        )

    if "silver_gares_freq_joined" in dfs:
        gold_dfs["gold_gares_freq"] = dfs["silver_gares_freq_joined"]

    return gold_dfs


if __name__ == "__main__":
    dfs_silver = read_all_parquets(phase="silver", date_str="2026-03-31")
    dfs_gold = transform_gold(dfs=dfs_silver)
    write_parquet_file(
        dfs=dfs_gold,
        phase="gold",
        date_str="2026-03-31",
        if_exists="overwrite")
    generate_metadata(
        phase="silver",
        date_str="2026-03-31",
        if_exists="overwrite")
