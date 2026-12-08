import polars as pl

def calculate_monthly_savings(df: pl.DataFrame):
    savings = (
        df
        .filter(
            pl.col("Sub-categorie").is_in([
                "Epargne",
                "Désépargne"
            ])
        )
        .with_columns([
            pl.when(pl.col("Sub-categorie") == "Epargne")
            .then(pl.col("montant_euros"))
            .otherwise(-pl.col("montant_euros"))
            .alias("montant_net"),

            pl.col("date_valeur")
            .dt.truncate("1mo")
            .alias("mois")
        ])
    )

    monthly = (
        savings
        .group_by(["mois", "personne"])
        .agg([
            pl.when(pl.col("montant_net") > 0)
            .then(pl.col("montant_net"))
            .otherwise(0)
            .sum()
            .alias("epargne"),

            pl.when(pl.col("montant_net") < 0)
            .then(-pl.col("montant_net"))
            .otherwise(0)
            .sum()
            .alias("desepargne"),

            pl.col("montant_net")
            .sum()
            .alias("epargne_nette")
        ])
        .sort(["personne", "mois"])
    )

    return monthly


def calculate_monthly_savings(df: pl.DataFrame) -> pl.DataFrame:
    if df.is_empty():
        return pl.DataFrame()

    savings = (
        df
        .filter(
            pl.col("Sub-categorie").is_in([
                "Epargne",
                "Désépargne"
            ])
        )
        .with_columns([
            pl.col("date_valeur")
            .dt.truncate("1mo")
            .alias("mois"),

            pl.when(pl.col("Sub-categorie") == "Epargne")
            .then(pl.col("montant_euros"))
            .otherwise(-pl.col("montant_euros"))
            .alias("montant_net")
        ])
    )

    monthly = (
        savings
        .group_by(["mois", "personne"])
        .agg([
            pl.when(pl.col("Sub-categorie") == "Epargne")
            .then(pl.col("montant_euros"))
            .otherwise(0)
            .sum()
            .alias("epargne"),

            pl.when(pl.col("Sub-categorie") == "Désépargne")
            .then(pl.col("montant_euros"))
            .otherwise(0)
            .sum()
            .alias("desepargne"),

            pl.col("montant_net")
            .sum()
            .alias("epargne_nette")
        ])
        .sort(["mois", "personne"])
    )

    return monthly


def calculate_net_savings(df: pl.DataFrame) -> dict:
    if df.is_empty():
        return {
            "epargne": 0,
            "desepargne": 0,
            "epargne_nette": 0
        }

    monthly = calculate_monthly_savings(df)

    return {
        "epargne": monthly["epargne"].sum(),
        "desepargne": monthly["desepargne"].sum(),
        "epargne_nette": monthly["epargne_nette"].sum()
    }


def calculate_cumulative_savings(df: pl.DataFrame) -> pl.DataFrame:
    monthly = calculate_monthly_savings(df)

    if monthly.is_empty():
        return pl.DataFrame()

    cumulative = (
        monthly
        .sort(["personne", "mois"])
        .with_columns(
            pl.col("epargne_nette")
            .cum_sum()
            .over("personne")
            .alias("epargne_cumulee")
        )
    )
    return cumulative


def calculate_savings_by_person(df: pl.DataFrame) -> pl.DataFrame:
    monthly = calculate_monthly_savings(df)

    if monthly.is_empty():
        return pl.DataFrame()

    result = (
        monthly
        .group_by("personne")
        .agg([
            pl.col("epargne").sum(),
            pl.col("desepargne").sum(),
            pl.col("epargne_nette").sum()
        ])
        .sort("epargne_nette", descending=True)
    )

    return result
