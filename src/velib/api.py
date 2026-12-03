"""Récupération des données JSON des API Vélib et Météo-France avec httpx."""

from typing import Any

import httpx

from velib.config import Settings

JSON = list[dict[str, Any]]


def recuperer_json(
    url: str,
    params: dict[str, str] | None = None,
    headers: dict[str, str] | None = None,
    timeout: float = 30.0,
    transport: httpx.BaseTransport | None = None,
) -> JSON:
    """Appelle une API et renvoie sa réponse JSON (une liste d'objets)."""
    with httpx.Client(timeout=timeout, follow_redirects=True, transport=transport) as client:
        reponse = client.get(url, params=params, headers=headers)
        reponse.raise_for_status()
    donnees = reponse.json()
    if not isinstance(donnees, list):
        raise ValueError(f"réponse inattendue de {url} : une liste JSON était attendue")
    return donnees


def recuperer_velib(settings: Settings, transport: httpx.BaseTransport | None = None) -> JSON:
    """Toutes les stations Vélib, en temps réel."""
    return recuperer_json(settings.velib_url, timeout=settings.http_timeout, transport=transport)


def recuperer_meteo(settings: Settings, transport: httpx.BaseTransport | None = None) -> JSON:
    """La dernière observation horaire de la station météo choisie."""
    return recuperer_json(
        f"{settings.meteo_url}/station/horaire",
        params={"id_station": settings.meteo_station_id, "format": "json"},
        headers={"apikey": settings.meteo_api_key},
        timeout=settings.http_timeout,
        transport=transport,
    )
