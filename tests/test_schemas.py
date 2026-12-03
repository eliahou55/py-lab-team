from typing import Any

from velib.schema_meteo import ObservationMeteo
from velib.schema_velib import StationVelib
from velib.validation import valider


def test_velib_les_stations_corrompues_sont_rejetees(json_velib: list[dict[str, Any]]) -> None:
    resultat = valider(json_velib, StationVelib)

    assert len(resultat.valides) == 4
    assert len(resultat.rejets) == 4


def test_velib_le_rejet_donne_la_raison(json_velib: list[dict[str, Any]]) -> None:
    rejets = valider(json_velib, StationVelib).rejets

    assert rejets[0]["position"] == "4"
    assert "capacity" in rejets[0]["erreur"]
    assert "coordonnees_geo.lat" in rejets[2]["erreur"]


def test_velib_validation_stricte_pas_de_texte_pour_un_nombre(json_velib: list[dict[str, Any]]) -> None:
    station = dict(json_velib[0], capacity="35")  # "35" en texte au lieu du nombre 35

    assert len(valider([station], StationVelib).rejets) == 1


def test_meteo_validation(json_meteo: list[dict[str, Any]]) -> None:
    resultat = valider(json_meteo, ObservationMeteo)

    assert len(resultat.valides) == 1
    assert len(resultat.rejets) == 1
    assert resultat.valides[0].t == 281.65
