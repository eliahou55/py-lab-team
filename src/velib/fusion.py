"""Fusion des stations Vélib avec la météo."""

import polars as pl


def fusionner(velib: pl.DataFrame, meteo: pl.DataFrame) -> pl.DataFrame:
    """Ajoute à chaque station la météo mesurée à l'heure la plus proche de sa mise à jour."""
    return (
        velib.sort("mise_a_jour")
        .join_asof(
            meteo.sort("heure_meteo"),
            left_on="mise_a_jour",
            right_on="heure_meteo",
            strategy="nearest",
        )
        .sort("identifiant")
    )
