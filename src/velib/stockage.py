"""Sauvegarde des données : JSON brut et Parquet propre."""

import json
from datetime import datetime
from pathlib import Path
from typing import Any

import polars as pl


def horodatage() -> str:
    """Renvoie la date et l'heure actuelles, par exemple 20261202_143005."""
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def sauvegarder_json(donnees: list[dict[str, Any]], dossier: Path, nom: str) -> Path:
    """Enregistre la réponse brute d'une API dans dossier/raw/."""
    chemin = dossier / "raw" / f"{nom}_{horodatage()}.json"
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(json.dumps(donnees, ensure_ascii=False, indent=2), encoding="utf-8")
    return chemin


def sauvegarder_parquet(df: pl.DataFrame, dossier: Path, nom: str) -> Path:
    """Enregistre un tableau propre au format Parquet dans dossier/clean/."""
    chemin = dossier / "clean" / f"{nom}_{horodatage()}.parquet"
    chemin.parent.mkdir(parents=True, exist_ok=True)
    df.write_parquet(chemin)
    return chemin
