"""Schéma Pydantic d'une observation météo (un objet du JSON de l'API Météo-France)."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ObservationMeteo(BaseModel):
    """Une observation horaire valide. Les unités sont celles de Météo-France."""

    model_config = ConfigDict(strict=True, extra="ignore")

    geo_id_insee: str = Field(min_length=1)  # identifiant de la station météo
    lat: float = Field(ge=-90, le=90)
    lon: float = Field(ge=-180, le=180)
    validity_time: datetime = Field(strict=False)  # heure de la mesure (UTC)
    t: float | None = Field(default=None, ge=200, le=340)  # température en Kelvin
    u: int | None = Field(default=None, ge=0, le=100)  # humidité en %
    ff: float | None = Field(default=None, ge=0)  # vent moyen en m/s
    raf: float | None = Field(default=None, ge=0)  # rafales en m/s
    rr1: float | None = None  # pluie sur 1 heure en mm (-0.1 = valeur non mesurable)
