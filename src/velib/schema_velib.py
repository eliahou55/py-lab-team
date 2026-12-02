"""Schéma Pydantic d'une station Vélib (un objet du JSON de l'API Open Data Paris)."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

OuiNon = Literal["OUI", "NON"]


class Coordonnees(BaseModel):
    """Position GPS de la station. Elle doit se trouver en Île-de-France."""

    model_config = ConfigDict(strict=True)

    lat: float = Field(ge=48.0, le=49.5)
    lon: float = Field(ge=1.4, le=3.6)


class StationVelib(BaseModel):
    """Une station valide. Tout objet qui ne respecte pas ces règles est rejeté."""

    model_config = ConfigDict(strict=True, extra="ignore", str_strip_whitespace=True)

    stationcode: str = Field(min_length=1)
    name: str = Field(min_length=1)
    is_installed: OuiNon
    capacity: int = Field(gt=0)
    numdocksavailable: int = Field(ge=0)
    numbikesavailable: int = Field(ge=0)
    mechanical: int = Field(ge=0)
    ebike: int = Field(ge=0)
    is_renting: OuiNon
    is_returning: OuiNon
    duedate: datetime = Field(strict=False)
    coordonnees_geo: Coordonnees
    nom_arrondissement_communes: str | None = None
    code_insee_commune: str | None = None

    @model_validator(mode="after")
    def verifier_total_velos(self) -> "StationVelib":
        """Le total de vélos doit être égal à mécaniques + électriques."""
        if self.mechanical + self.ebike != self.numbikesavailable:
            raise ValueError("total vélos différent de mécaniques + électriques")
        return self
