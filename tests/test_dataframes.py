from typing import Any

import polars as pl

from velib.meteo_df import MeteoDataFrame
from velib.velib_df import VelibDataFrame


def test_velib_garde_seulement_les_stations_valides(json_velib: list[dict[str, Any]]) -> None:
    velib = VelibDataFrame(json_velib)

    assert velib.nettoyer().height == 4
    assert len(velib.rejets) == 4


def test_velib_coordonnees_et_booleens(json_velib: list[dict[str, Any]]) -> None:
    df = VelibDataFrame(json_velib).nettoyer()

    assert df["latitude"].to_list() == [48.86] * 4
    assert df["longitude"].to_list() == [2.35] * 4
    assert df["en_fonctionnement"].dtype == pl.Boolean


def test_velib_taux_de_remplissage(json_velib: list[dict[str, Any]]) -> None:
    df = VelibDataFrame(json_velib).nettoyer()
    taux = dict(zip(df["nom"].to_list(), df["taux_remplissage"].to_list()))

    assert taux["Benjamin Godard - Victor Hugo"] == 7 / 35
    assert taux["Charonne - Robert et Sonia Delaunay"] == 0.0
    assert taux["Bastille"] == 1.0


def test_meteo_conversion_des_unites(json_meteo: list[dict[str, Any]]) -> None:
    df = MeteoDataFrame(json_meteo).nettoyer()

    assert df.height == 1
    assert df["temperature_c"][0] == 8.5  # 281,65 K
    assert df["vent_kmh"][0] == 12.2  # 3,4 m/s
    assert df["pluie_mm"][0] == 0.0  # -0,1 remplacé par 0
