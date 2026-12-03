"""Outil commun : valider une liste d'objets JSON avec un modèle Pydantic."""

from dataclasses import dataclass, field
from typing import Any

from pydantic import BaseModel, ValidationError


@dataclass
class ResultatValidation[M: BaseModel]:
    """Les objets valides d'un côté, les objets rejetés (avec la raison) de l'autre."""

    valides: list[M] = field(default_factory=list)
    rejets: list[dict[str, str]] = field(default_factory=list)


def valider[M: BaseModel](elements: list[dict[str, Any]], modele: type[M]) -> ResultatValidation[M]:
    """Valide chaque élément : les bons vont dans `valides`, les corrompus dans `rejets`."""
    resultat: ResultatValidation[M] = ResultatValidation()
    for position, element in enumerate(elements):
        try:
            resultat.valides.append(modele.model_validate(element))
        except ValidationError as erreur:
            raison = "; ".join(
                f"{'.'.join(str(x) for x in e['loc']) or 'objet'}: {e['msg']}" for e in erreur.errors()
            )
            resultat.rejets.append({"position": str(position), "erreur": raison})
    return resultat
