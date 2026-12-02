"""Lecture de la configuration depuis le fichier configs/.env."""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Tous les réglages du projet, lus dans configs/.env (ou dans les variables d'environnement)."""

    model_config = SettingsConfigDict(
        env_file="configs/.env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    velib_url: str
    meteo_url: str
    meteo_api_key: str
    meteo_station_id: str = "75114001"
    http_timeout: float = 30.0
    data_dir: Path = Path("data")


def charger_settings() -> Settings:
    """Crée l'objet Settings (erreur claire si une valeur obligatoire manque dans .env)."""
    return Settings()  # type: ignore[call-arg]
