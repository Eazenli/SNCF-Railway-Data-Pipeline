import polars as pl


def build_silver_joined_tables(dfs: dict[str, pl.DataFrame]) -> dict[str, pl.DataFrame]:
    dfs_joined = dfs.copy()

    # --- Join for railway station data and frequency data ---
    df_freq = dfs["frequentation-gares"]
    df_gares = dfs["gares-de-voyageurs"]

    df_gares_freq_joined = df_freq.join(
        df_gares, on="code_uic"
    ).with_columns(
        pl.coalesce(["nom_gare", "nom_gare_right"]).alias(
            "nom_gare")
    ).drop("nom_gare_right")

    dfs_joined["gares_freq_joined"] = df_gares_freq_joined

    # --- Concat TVG and Intercités train data ---
    df_intercites = dfs["regularite-mensuelle-intercites"]
    df_tgv = dfs["regularite-mensuelle-tgv-aqst"]

    df_tgv_intercites_joined = pl.concat(
        [df_tgv, df_intercites], how="diagonal")

    dfs_joined["regularite_mensuelle_tgv_intercites_joined"] = df_tgv_intercites_joined

    return dfs_joined
