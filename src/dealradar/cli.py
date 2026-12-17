"""Interface en ligne de commande de dealradar.

Exemples d'utilisation dans un terminal :

.. code-block:: bash

   dealradar critair diesel 2009
   dealradar critair essence 2015 --verbose
   dealradar critair électrique --log-file logs/dealradar.log
   dealradar --help
"""

import logging
import sys

from cyclopts import App

from dealradar import __version__
from dealradar.critair import critair as calculer_critair
from dealradar.journal import configurer_logging

logger = logging.getLogger(__name__)

app = App(
    name="dealradar",
    help="Assistant gratuit pour évaluer les voitures d'occasion.",
    version=__version__,
)


@app.command
def critair(
    carburant: str,
    annee: int | None = None,
    *,
    verbose: bool = False,
    log_file: str | None = None,
) -> int:
    """Affiche la vignette Crit'Air d'une voiture.

    Args:
        carburant: Énergie du véhicule : essence, diesel, électrique, gpl,
            hybride rechargeable...
        annee: Année de première mise en circulation (obligatoire pour
            l'essence et le diesel).
        verbose: Affiche aussi les messages de log détaillés.
        log_file: Fichier dans lequel écrire aussi les logs.

    Returns:
        Le code de sortie : 0 si tout va bien, 1 en cas d'erreur.
    """
    configurer_logging("INFO" if verbose else "WARNING", log_file)
    logger.info("Commande critair : carburant=%s, annee=%s", carburant, annee)

    try:
        vignette = calculer_critair(carburant, annee)
    except ValueError as erreur:
        print(f"Erreur : {erreur}", file=sys.stderr)
        return 1

    if vignette is None:
        print("Véhicule non classé : il n'a droit à aucune vignette Crit'Air.")
    else:
        print(f"Vignette Crit'Air : {vignette}")
    return 0


def main() -> None:
    """Point d'entrée de la commande ``dealradar``."""
    sys.exit(app())