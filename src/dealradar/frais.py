"""Calcul du prix de la carte grise d'une voiture d'occasion.

Formule utilisée :

    chevaux fiscaux x tarif de la région + taxe fixe + acheminement

La taxe régionale est divisée par deux pour une voiture de 10 ans ou plus.

Simplifications : l'âge est calculé avec l'année seulement, et les réductions
accordées par certaines régions aux voitures électriques sont ignorées.
"""

import json
import logging
import unicodedata
from importlib.resources import files

logger = logging.getLogger(__name__)

TAXE_FIXE = 11.0
"""Taxe fixe, en euros."""

ACHEMINEMENT = 2.76
"""Envoi de la carte grise par courrier, en euros."""

AGE_DEMI_TARIF = 10
"""Âge à partir duquel la taxe régionale est divisée par deux."""

_DONNEES = json.loads(
    (files("dealradar") / "data" / "tarifs_regions.json").read_text(encoding="utf-8")
)

ANNEE_TARIFS = _DONNEES["annee"]
"""Année des tarifs fournis avec le package."""

TARIFS_REGIONS = _DONNEES["tarifs"]
"""Prix du cheval fiscal de chaque région, en euros."""


def _simplifier(texte: str) -> str:
    """Enlève les accents, les majuscules, les tirets et les apostrophes."""
    decompose = unicodedata.normalize("NFD", texte.lower())
    sans_accent = "".join(c for c in decompose if not unicodedata.combining(c))
    for signe in "-'’":
        sans_accent = sans_accent.replace(signe, " ")
    return " ".join(sans_accent.split())


def tarif_region(region: str) -> float:
    """Donne le prix du cheval fiscal dans une région.

    Args:
        region: Nom de la région. Les majuscules, les accents et les tirets
            n'ont pas d'importance.

    Returns:
        Le prix d'un cheval fiscal, en euros.

    Raises:
        ValueError: Si la région est inconnue.

    Examples:
        >>> tarif_region("Bretagne")
        60.0
        >>> tarif_region("ile de france")
        68.95
    """
    for nom, tarif in TARIFS_REGIONS.items():
        if _simplifier(nom) == _simplifier(region):
            return tarif
    raise ValueError(
        f"Région inconnue : {region!r}. "
        f"Choix possibles : {', '.join(TARIFS_REGIONS)}."
    )


def prix_carte_grise(region: str, chevaux: int, annee: int) -> float:
    """Calcule le prix de la carte grise d'une voiture d'occasion.

    Args:
        region: Région où habite l'acheteur.
        chevaux: Puissance fiscale (case P.6 de la carte grise).
        annee: Année de première mise en circulation de la voiture.

    Returns:
        Le prix de la carte grise, en euros.

    Raises:
        ValueError: Si la région est inconnue ou si les chevaux fiscaux ne
            sont pas positifs.

    Examples:
        >>> prix_carte_grise("Bretagne", 5, 2020)
        313.76
        >>> prix_carte_grise("Bretagne", 5, 2010)
        163.76
    """
    if chevaux <= 0:
        raise ValueError("Le nombre de chevaux fiscaux doit être positif.")

    taxe_regionale = chevaux * tarif_region(region)
    if ANNEE_TARIFS - annee >= AGE_DEMI_TARIF:
        taxe_regionale = taxe_regionale / 2

    prix = round(taxe_regionale + TAXE_FIXE + ACHEMINEMENT, 2)
    logger.info(
        "Carte grise calculée : région=%s, chevaux=%s, année=%s -> %s euros",
        region, chevaux, annee, prix,
    )
    return prix