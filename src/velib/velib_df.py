"""Classe VelibDataFrame : JSON de l'API Vélib -> DataFrame Polars propre."""

from typing import Any

import polars as pl

from velib.schema_velib import StationVelib
from velib.validation import valider


class VelibDataFrame:
    """Valide le JSON Vélib avec Pydantic, puis le transforme en tableau Polars nettoyé."""

    def __init__(self, donnees_json: list[dict[str, Any]]) -> None:
        resultat = valider(donnees_json, StationVelib)
        self.stations: list[StationVelib] = resultat.valides
        self.rejets: list[dict[str, str]] = resultat.rejets

    def vers_dataframe(self) -> pl.DataFrame:
        """Une ligne par station valide, une colonne par champ."""
        return pl.DataFrame([station.model_dump() for station in self.stations])

    def nettoyer(self) -> pl.DataFrame:
        """Renomme les colonnes en français, sépare les coordonnées, convertit OUI/NON, calcule le remplissage."""
        df = self.vers_dataframe()
        return (
            df.select(
                pl.col("stationcode").alias("identifiant"),
                pl.col("name").alias("nom"),
                pl.col("nom_arrondissement_communes").alias("commune"),
                pl.col("code_insee_commune").alias("code_insee"),
                (pl.col("is_installed") == "OUI").alias("en_fonctionnement"),
                (pl.col("is_renting") == "OUI").alias("location_possible"),
                (pl.col("is_returning") == "OUI").alias("retour_possible"),
                pl.col("capacity").alias("capacite"),
                pl.col("numdocksavailable").alias("places_libres"),
                pl.col("numbikesavailable").alias("velos_disponibles"),
                pl.col("mechanical").alias("velos_mecaniques"),
                pl.col("ebike").alias("velos_electriques"),
                pl.col("coordonnees_geo").struct.field("lat").alias("latitude"),
                pl.col("coordonnees_geo").struct.field("lon").alias("longitude"),
                pl.col("duedate").dt.convert_time_zone("UTC").alias("mise_a_jour"),
            )
            .with_columns(
                # taux de remplissage entre 0 et 1 (certaines stations ont plus de vélos que de places)
                (pl.col("velos_disponibles") / pl.col("capacite")).clip(0.0, 1.0).alias("taux_remplissage")
            )
            .unique(subset="identifiant", keep="first")
            .sort("identifiant")
        )
