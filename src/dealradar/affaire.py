"""Verdict sur une annonce : est-ce une bonne affaire ?

Le verdict dépend de l'écart entre le prix demandé et le juste prix :

- 30 % moins cher ou plus : offre suspecte (arnaque ou défaut caché ?) ;
- de 15 à 30 % moins cher : excellente affaire ;
- de 5 à 15 % moins cher : bonne affaire ;
- entre 5 % moins cher et 5 % plus cher : prix correct ;
- plus de 5 % plus cher : trop cher.
"""

import logging
from dataclasses import dataclass

logger = logging.getLogger(__name__)

SEUILS = (
    (-30, "OFFRE SUSPECTE"),
    (-15, "EXCELLENTE AFFAIRE"),
    (-5, "BONNE AFFAIRE"),
    (5, "PRIX CORRECT"),
)
"""Écart maximal en pourcentage, et verdict correspondant."""


@dataclass(frozen=True)
class Affaire:
    """Résultat de la comparaison entre prix demandé et juste prix."""

    ecart: float
    """Écart en pourcentage, négatif si la voiture est moins chère."""

    verdict: str
    """Verdict en toutes lettres."""


def juger_affaire(prix_demande: float, juste_prix: float) -> Affaire:
    """Compare le prix d'une annonce au juste prix estimé.

    Args:
        prix_demande: Prix affiché dans l'annonce, en euros.
        juste_prix: Prix estimé, par exemple avec
            :func:`dealradar.prix.estimer_prix`.

    Returns:
        L'écart en pourcentage et le verdict.

    Raises:
        ValueError: Si l'un des deux prix n'est pas positif.

    Examples:
        >>> juger_affaire(9000, 10000)
        Affaire(ecart=-10.0, verdict='BONNE AFFAIRE')
        >>> juger_affaire(12000, 10000).verdict
        'TROP CHER'
    """
    if prix_demande <= 0 or juste_prix <= 0:
        raise ValueError("Les prix doivent être positifs.")

    ecart = round((prix_demande - juste_prix) / juste_prix * 100, 1)
    verdict = "TROP CHER"
    for maximum, texte in SEUILS:
        if ecart <= maximum:
            verdict = texte
            break

    logger.info("Verdict : %s (écart de %s %%)", verdict, ecart)
    return Affaire(ecart, verdict)