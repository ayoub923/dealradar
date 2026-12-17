"""Calcul de la vignette Crit'Air d'une voiture particulière.

La vignette Crit'Air classe les véhicules selon leurs émissions polluantes.
Elle conditionne l'accès aux zones à faibles émissions (ZFE) des grandes
villes françaises.

Règles utilisées (arrêté du 21 juin 2016, voitures particulières) :

- électrique ou hydrogène : Crit'Air 0 ;
- gaz (GPL, GNV) ou hybride rechargeable : Crit'Air 1 ;
- essence : 1 à partir de 2011, 2 de 2006 à 2010, 3 de 1997 à 2005 ;
- diesel : 2 à partir de 2011, 3 de 2006 à 2010, 4 de 2001 à 2005,
  5 de 1997 à 2000 ;
- essence ou diesel avant 1997 : non classé.
"""

import logging

logger = logging.getLogger(__name__)

CARBURANTS = ("essence", "diesel", "electrique", "hydrogene", "gaz", "hybride_rechargeable")
"""Carburants acceptés par la fonction :func:`critair`."""

SYNONYMES = {
    "gazole": "diesel",
    "gasoil": "diesel",
    "hybride": "essence",
    "gpl": "gaz",
    "gnv": "gaz",
    "hybride rechargeable": "hybride_rechargeable",
    "phev": "hybride_rechargeable",
}
"""Autres façons d'écrire un carburant, et leur équivalent."""


def normaliser_carburant(carburant: str) -> str:
    """Met un carburant écrit librement sous la forme attendue.

    Args:
        carburant: Carburant tel que l'utilisateur l'écrit, par exemple
            ``"Diesel"``, ``"Gazole"`` ou ``"électrique"``.

    Returns:
        Le carburant en minuscules et sans accent, par exemple ``"diesel"``.

    Raises:
        ValueError: Si le carburant n'est pas reconnu.

    Examples:
        >>> normaliser_carburant("Électrique")
        'electrique'
        >>> normaliser_carburant("Gazole")
        'diesel'
    """
    texte = carburant.strip().lower().replace("é", "e").replace("è", "e")
    texte = SYNONYMES.get(texte, texte)
    if texte not in CARBURANTS:
        raise ValueError(
            f"Carburant inconnu : {carburant!r}. Choix possibles : {', '.join(CARBURANTS)}."
        )
    return texte


def critair(carburant: str, annee: int | None = None) -> int | None:
    """Calcule la vignette Crit'Air d'une voiture particulière.

    Args:
        carburant: Énergie du véhicule (``"essence"``, ``"diesel"``,
            ``"électrique"``, ``"gpl"``, ``"hybride rechargeable"``...).
        annee: Année de première mise en circulation (case B de la carte
            grise). Obligatoire pour un véhicule essence ou diesel.

    Returns:
        Le numéro de la vignette, de 0 (le plus propre) à 5, ou ``None`` si
        le véhicule n'est pas classé.

    Raises:
        ValueError: Si le carburant est inconnu, ou si l'année manque pour un
            véhicule essence ou diesel.

    Examples:
        >>> critair("essence", 2015)
        1
        >>> critair("diesel", 2009)
        3
        >>> critair("électrique")
        0
        >>> critair("diesel", 1995) is None
        True
    """
    carburant = normaliser_carburant(carburant)

    if carburant in ("electrique", "hydrogene"):
        vignette = 0
    elif carburant in ("gaz", "hybride_rechargeable"):
        vignette = 1
    elif annee is None:
        raise ValueError("L'année est obligatoire pour un véhicule essence ou diesel.")
    elif carburant == "essence":
        if annee >= 2011:
            vignette = 1
        elif annee >= 2006:
            vignette = 2
        elif annee >= 1997:
            vignette = 3
        else:
            vignette = None
    else:  # diesel
        if annee >= 2011:
            vignette = 2
        elif annee >= 2006:
            vignette = 3
        elif annee >= 2001:
            vignette = 4
        elif annee >= 1997:
            vignette = 5
        else:
            vignette = None

    logger.info("Crit'Air calculée : carburant=%s, année=%s -> %s", carburant, annee, vignette)
    return vignette