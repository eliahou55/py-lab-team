"""Données d'exemple au format des API (pas besoin d'Internet pour les tests)."""

from typing import Any

import pytest


def station(code: str, nom: str, capacite: int, mecaniques: int, electriques: int, **autres: Any) -> dict[str, Any]:
    """Fabrique une station Vélib au même format que l'API Open Data Paris."""
    velos = mecaniques + electriques
    donnees: dict[str, Any] = {
        "stationcode": code,
        "name": nom,
        "is_installed": "OUI",
        "capacity": capacite,
        "numdocksavailable": max(capacite - velos, 0),
        "numbikesavailable": velos,
        "mechanical": mecaniques,
        "ebike": electriques,
        "is_renting": "OUI",
        "is_returning": "OUI",
        "duedate": "2026-12-02T18:51:20+00:00",
        "coordonnees_geo": {"lon": 2.35, "lat": 48.86},
        "nom_arrondissement_communes": "Paris",
        "code_insee_commune": "75056",
        "station_opening_hours": None,
    }
    donnees.update(autres)
    return donnees


@pytest.fixture
def json_velib() -> list[dict[str, Any]]:
    """4 stations valides et 4 stations corrompues."""
    return [
        station("16107", "Benjamin Godard - Victor Hugo", 35, 2, 5),
        station("11104", "Charonne - Robert et Sonia Delaunay", 20, 0, 0),
        station("12001", "Bastille", 40, 30, 10),
        station("31104", "Mairie de Montreuil", 30, 3, 0, nom_arrondissement_communes="Montreuil"),
        # corrompues :
        station("1", "Capacité nulle", 0, 0, 0),
        station("2", "Texte au lieu d'un nombre", 20, 1, 1, capacity="vingt"),
        station("3", "Coordonnées hors Île-de-France", 20, 1, 1, coordonnees_geo={"lon": 0.0, "lat": 0.0}),
        station("4", "Total faux", 20, 1, 1, numbikesavailable=9),
    ]


@pytest.fixture
def json_meteo() -> list[dict[str, Any]]:
    """Une observation valide (Paris-Montsouris) et une corrompue."""
    return [
        {
            "lat": 48.821667,
            "lon": 2.337833,
            "geo_id_insee": "75114001",
            "validity_time": "2026-12-02T19:00:00Z",
            "t": 281.65,
            "u": 94,
            "ff": 3.4,
            "raf": 6.0,
            "rr1": -0.1,
        },
        {"geo_id_insee": "75114001", "lat": 48.82, "lon": 2.33, "validity_time": "hier", "t": 900.0},
    ]
