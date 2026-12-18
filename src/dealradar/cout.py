"""Coût réel d'une voiture sur plusieurs années.

Formule utilisée :

    achat + carte grise + énergie + entretien - revente

L'assurance, le stationnement et les réparations imprévues ne sont pas
comptés. Les consommations et les prix sont des moyennes : le résultat est un
ordre de grandeur, utile pour comparer deux voitures.
"""

import json
import logging
from dataclasses import dataclass
from importlib.resources import files

from dealradar.critair import normaliser_carburant
from dealradar.frais import prix_carte_grise

logger = logging.getLogger(__name__)

_DONNEES = json.loads(
    (files("dealradar") / "data" / "couts.json").read_text(encoding="utf-8")
)

KM_PAR_AN = _DONNEES["km_par_an"]
"""Kilométrage annuel moyen d'une voiture en France."""

DECOTE_PAR_AN = _DONNEES["decote_par_an"]
"""Part de sa valeur qu'une voiture perd chaque année (hypothèse)."""


@dataclass(frozen=True)
class CoutReel:
    """Détail du coût réel, en euros."""

    achat: int
    """Prix d'achat."""

    carte_grise: int
    """Prix de la carte grise."""

    energie: int
    """Carburant ou électricité."""

    entretien: int
    """Entretien courant."""

    revente: int
    """Prix de revente estimé à la fin."""

    @property
    def total(self) -> int:
        """Coût total, une fois la voiture revendue."""
        depenses = self.achat + self.carte_grise + self.energie + self.entretien
        return depenses - self.revente


def cout_reel(
    prix: float,
    annee: int,
    carburant: str,
    region: str,
    chevaux: int,
    duree: int = 5,
    km_par_an: int = KM_PAR_AN,
) -> CoutReel:
    """Calcule le coût réel d'une voiture sur plusieurs années.

    Args:
        prix: Prix d'achat, en euros.
        annee: Année de première mise en circulation.
        carburant: Carburant, par exemple ``"essence"``.
        region: Région où habite l'acheteur.
        chevaux: Puissance fiscale (case P.6 de la carte grise).
        duree: Nombre d'années de possession.
        km_par_an: Kilomètres parcourus chaque année.

    Returns:
        Le détail du coût. Le total est dans ``total``.

    Raises:
        ValueError: Si une valeur est invalide, ou si le carburant n'a pas de
            données de consommation.

    Examples:
        >>> cout = cout_reel(10000, 2020, "essence", "Bretagne", 5)
        >>> cout.carte_grise
        314
        >>> cout.total
        18528
    """
    if prix <= 0 or duree <= 0 or km_par_an < 0:
        raise ValueError("Le prix, la durée et le kilométrage doivent être positifs.")

    carburant = normaliser_carburant(carburant)
    if carburant not in _DONNEES["energies"]:
        raise ValueError(f"Pas de données de consommation pour : {carburant}.")
    energie = _DONNEES["energies"][carburant]

    prix_100_km = energie["pour_100_km"] * energie["prix_unite"]
    cout = CoutReel(
        achat=round(prix),
        carte_grise=round(prix_carte_grise(region, chevaux, annee)),
        energie=round(duree * km_par_an / 100 * prix_100_km),
        entretien=round(duree * energie["entretien_par_an"]),
        revente=round(prix * (1 - DECOTE_PAR_AN) ** duree),
    )
    logger.info("Coût réel sur %s ans : %s euros", duree, cout.total)
    return cout