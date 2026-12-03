from pathlib import Path
from typing import Any

import pytest
from typer.testing import CliRunner

from velib import cli
from velib.fusion import fusionner
from velib.meteo_df import MeteoDataFrame
from velib.top import classement
from velib.velib_df import VelibDataFrame


def test_fusion_ajoute_la_meteo_a_chaque_station(
    json_velib: list[dict[str, Any]], json_meteo: list[dict[str, Any]]
) -> None:
    df = fusionner(VelibDataFrame(json_velib).nettoyer(), MeteoDataFrame(json_meteo).nettoyer())

    assert df.height == 4
    assert df["temperature_c"].to_list() == [8.5] * 4


def test_classement_plus_vides_et_plus_pleines(
    json_velib: list[dict[str, Any]], json_meteo: list[dict[str, Any]]
) -> None:
    df = fusionner(VelibDataFrame(json_velib).nettoyer(), MeteoDataFrame(json_meteo).nettoyer())

    assert classement(df, nombre=1)["nom"][0] == "Charonne - Robert et Sonia Delaunay"
    assert classement(df, nombre=1, pleines=True)["nom"][0] == "Bastille"


def test_commande_top(
    json_velib: list[dict[str, Any]],
    json_meteo: list[dict[str, Any]],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # pas d'appel à Internet : on remplace les deux API par les données d'exemple
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("VELIB_URL", "https://velib.test")
    monkeypatch.setenv("METEO_URL", "https://meteo.test")
    monkeypatch.setenv("METEO_API_KEY", "cle-de-test")
    monkeypatch.setattr(cli, "recuperer_velib", lambda settings: json_velib)
    monkeypatch.setattr(cli, "recuperer_meteo", lambda settings: json_meteo)

    resultat = CliRunner().invoke(cli.app, ["top", "--nombre", "3"])

    assert resultat.exit_code == 0, resultat.output
    assert "4 stations valides" in resultat.output
    assert "Charonne" in resultat.output
    assert "8.5 °C" in resultat.output
    assert list((tmp_path / "data" / "clean").glob("velib_meteo_*.parquet"))
