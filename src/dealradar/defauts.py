"""Défauts connus de certains modèles de voitures.

Les défauts viennent d'un fichier JSON, avec une source pour chacun. Ils ne
concernent que certains moteurs ou certaines boîtes de vitesses : un défaut
affiché est un point à vérifier, pas une panne certaine.
"""

import json
import logging
from dataclasses import dataclass
from importlib.resources import files

from dealradar.critair import normaliser_carburant
from dealradar.frais import _simplifier

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Defaut:
    """Un défaut connu."""

    titre: str
    """Description courte du défaut."""

    conseil: str
    """Ce qu'il faut vérifier avant d'acheter."""

    cout: int
    """Ordre de grandeur de la réparation, en euros."""

    source: str
    """Adresse de la page qui décrit le défaut."""


_FICHES = json.loads(
    (files("dealradar") / "data" / "defauts.json").read_text(encoding="utf-8")
)


def defauts_connus(
    marque: str, modele: str, annee: int, carburant: str
) -> list[Defaut]:
    """Cherche les défauts connus d'une voiture.

    Args:
        marque: Marque, par exemple ``"Peugeot"``.
        modele: Modèle, par exemple ``"308"``.
        annee: Année de première mise en circulation.
        carburant: Carburant, par exemple ``"essence"``.

    Returns:
        La liste des défauts à vérifier. Elle est vide si aucun défaut n'est
        enregistré, ce qui ne garantit pas que la voiture soit sans défaut.

    Raises:
        ValueError: Si le carburant est inconnu.

    Examples:
        >>> for defaut in defauts_connus("Peugeot", "308", 2017, "essence"):
        ...     print(defaut.titre)
        courroie de distribution du moteur 1.2 PureTech
        >>> defauts_connus("Toyota", "Yaris", 2017, "essence")
        []
    """
    carburant = normaliser_carburant(carburant)
    resultat = []
    for fiche in _FICHES:
        meme_marque = _simplifier(fiche["marque"]) == _simplifier(marque)
        meme_modele = _simplifier(modele) in [_simplifier(m) for m in fiche["modeles"]]
        bonne_annee = fiche["annee_min"] <= annee <= fiche["annee_max"]
        # Sans carburant dans la fiche, le défaut touche tous les carburants.
        bon_carburant = fiche["carburant"] in (None, carburant)
        if meme_marque and meme_modele and bonne_annee and bon_carburant:
            resultat.append(
                Defaut(fiche["titre"], fiche["conseil"], fiche["cout"], fiche["source"])
            )

    logger.info("%d défaut(s) connu(s) : %s %s %s", len(resultat), marque, modele, annee)
    return resultat