"""Classe MeteoDataFrame : JSON de l'API Météo-France -> DataFrame Polars propre."""

from typing import Any

import polars as pl

from velib.schema_meteo import ObservationMeteo
from velib.validation import valider

KELVIN = 273.15  # 0 °C = 273,15 K
MS_VERS_KMH = 3.6  # 1 m/s = 3,6 km/h


class MeteoDataFrame:
    """Valide le JSON Météo-France avec Pydantic, puis le transforme en tableau Polars nettoyé."""

    def __init__(self, donnees_json: list[dict[str, Any]]) -> None:
        resultat = valider(donnees_json, ObservationMeteo)
        self.observations: list[ObservationMeteo] = resultat.valides
        self.rejets: list[dict[str, str]] = resultat.rejets

    def vers_dataframe(self) -> pl.DataFrame:
        """Une ligne par observation valide, une colonne par champ."""
        return pl.DataFrame([observation.model_dump() for observation in self.observations])

    def nettoyer(self) -> pl.DataFrame:
        """Convertit les unités (°C, km/h), corrige la pluie négative et renomme les colonnes."""
        df = self.vers_dataframe()
        return (
            df.select(
                pl.col("geo_id_insee").alias("station_meteo"),
                pl.col("validity_time").dt.convert_time_zone("UTC").alias("heure_meteo"),
                (pl.col("t") - KELVIN).round(1).alias("temperature_c"),
                pl.col("u").alias("humidite_pct"),
                (pl.col("ff") * MS_VERS_KMH).round(1).alias("vent_kmh"),
                (pl.col("raf") * MS_VERS_KMH).round(1).alias("rafales_kmh"),
                # -0.1 veut dire "pluie trop faible pour être mesurée" : on la remplace par 0
                pl.col("rr1").clip(lower_bound=0.0).alias("pluie_mm"),
            )
            .unique(subset="heure_meteo", keep="first")
            .sort("heure_meteo")
        )
