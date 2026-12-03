from pathlib import Path

import httpx
import polars as pl
import pytest

from velib.api import recuperer_json, recuperer_meteo
from velib.config import Settings
from velib.stockage import sauvegarder_json, sauvegarder_parquet


def faux_settings() -> Settings:
    return Settings(
        velib_url="https://velib.test/stations.json",
        meteo_url="https://meteo.test/DPObs/v2",
        meteo_api_key="cle-de-test",
        meteo_station_id="75114001",
    )


def test_recuperer_json_renvoie_une_liste() -> None:
    transport = httpx.MockTransport(lambda requete: httpx.Response(200, json=[{"a": 1}]))

    assert recuperer_json("https://api.test", transport=transport) == [{"a": 1}]


def test_recuperer_json_refuse_une_reponse_qui_n_est_pas_une_liste() -> None:
    transport = httpx.MockTransport(lambda requete: httpx.Response(200, json={"erreur": "oups"}))

    with pytest.raises(ValueError):
        recuperer_json("https://api.test", transport=transport)


def test_recuperer_json_leve_une_erreur_http() -> None:
    transport = httpx.MockTransport(lambda requete: httpx.Response(500))

    with pytest.raises(httpx.HTTPStatusError):
        recuperer_json("https://api.test", transport=transport)


def test_recuperer_meteo_envoie_la_cle_et_la_station() -> None:
    requetes: list[httpx.Request] = []

    def repondre(requete: httpx.Request) -> httpx.Response:
        requetes.append(requete)
        return httpx.Response(200, json=[{"t": 280.0}])

    recuperer_meteo(faux_settings(), transport=httpx.MockTransport(repondre))

    assert requetes[0].headers["apikey"] == "cle-de-test"
    assert requetes[0].url.params["id_station"] == "75114001"
    assert requetes[0].url.params["format"] == "json"


def test_sauvegardes(tmp_path: Path) -> None:
    chemin_json = sauvegarder_json([{"a": 1}], tmp_path, "velib")
    chemin_parquet = sauvegarder_parquet(pl.DataFrame({"a": [1, 2]}), tmp_path, "velib")

    assert chemin_json.exists()
    assert pl.read_parquet(chemin_parquet)["a"].to_list() == [1, 2]
