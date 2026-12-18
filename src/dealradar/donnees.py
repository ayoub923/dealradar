"""Chargement des annonces de voitures d'occasion.

Le package contient un jeu d'annonces d'exemple. Ces annonces sont simulées :
elles servent à faire fonctionner et à tester dealradar.
"""

import logging
from importlib.resources import files

import pandas as pd

logger = logging.getLogger(__name__)

COLONNES = ("marque", "modele", "annee", "km", "carburant", "prix")
"""Colonnes obligatoires d'un fichier d'annonces."""


def charger_annonces(chemin: str | None = None) -> pd.DataFrame:
    """Charge un fichier CSV d'annonces.

    Args:
        chemin: Chemin du fichier CSV. Sans chemin, les annonces d'exemple
            fournies avec le package sont utilisées.

    Returns:
        Un tableau pandas avec une ligne par annonce.

    Raises:
        FileNotFoundError: Si le fichier n'existe pas.
        ValueError: Si une colonne obligatoire est absente.

    Examples:
        >>> annonces = charger_annonces()
        >>> len(annonces)
        2000
        >>> list(annonces.columns)
        ['marque', 'modele', 'annee', 'km', 'carburant', 'prix']
    """
    source = chemin or files("dealradar") / "data" / "annonces.csv"
    # dtype : on garde le modèle en texte, car "308" n'est pas une quantité.
    annonces = pd.read_csv(source, dtype={"modele": str})

    manquantes = [colonne for colonne in COLONNES if colonne not in annonces.columns]
    if manquantes:
        raise ValueError(f"Colonnes manquantes : {', '.join(manquantes)}.")

    logger.info("%d annonces chargées depuis %s", len(annonces), chemin or "le package")
    return annonces