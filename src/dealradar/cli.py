"""Interface en ligne de commande de dealradar.

Exemples d'utilisation dans un terminal :

.. code-block:: bash

   dealradar critair diesel 2009
   dealradar critair essence 2015 --verbose
   dealradar critair électrique --log-file logs/dealradar.log
   dealradar --help
"""

import importlib.util
import logging
import subprocess
import sys
from pathlib import Path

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


@app.command
def entrainer(
    fichier: str,
    sortie: str = "modele.joblib",
    *,
    verbose: bool = False,
    log_file: str | None = None,
) -> int:
    """Entraîne le modèle de prix sur votre propre fichier d'annonces.

    Args:
        fichier: Fichier CSV avec les colonnes marque, modele, annee, km,
            carburant et prix.
        sortie: Fichier dans lequel enregistrer le modèle entraîné.
        verbose: Affiche aussi les messages de log détaillés.
        log_file: Fichier dans lequel écrire aussi les logs.

    Returns:
        Le code de sortie : 0 si tout va bien, 1 en cas d'erreur.
    """
    configurer_logging("INFO" if verbose else "WARNING", log_file)
    logger.info("Commande entrainer : fichier=%s, sortie=%s", fichier, sortie)

    # Import ici et pas en haut : scikit-learn est long à charger, et les
    # autres commandes n'en ont pas besoin.
    from dealradar.donnees import charger_annonces
    from dealradar.prix import EstimateurPrix, evaluer, sauvegarder_estimateur

    try:
        annonces = charger_annonces(fichier).dropna()
        if len(annonces) < 20:
            raise ValueError("Il faut au moins 20 annonces complètes.")
        scores = evaluer(annonces)
        sauvegarder_estimateur(EstimateurPrix(annonces), sortie)
    except (OSError, ValueError) as erreur:
        print(f"Erreur : {erreur}", file=sys.stderr)
        return 1

    print(f"Annonces utilisées : {len(annonces)}")
    print(f"Erreur moyenne     : {scores['erreur_moyenne']:.0f} €")
    print(f"Score R²           : {scores['r2']}")
    print(f"Modèle enregistré  : {sortie}")
    return 0



@app.command
def analyse(
    *,
    marque: str,
    modele: str,
    annee: int,
    km: int,
    carburant: str,
    prix: int,
    region: str,
    cv: int,
    modele_prix: str | None = None,
    verbose: bool = False,
    log_file: str | None = None,
) -> int:
    """Analyse une annonce et dit si c'est une bonne affaire.

    Args:
        marque: Marque de la voiture, par exemple Peugeot.
        modele: Modèle de la voiture, par exemple 308.
        annee: Année de première mise en circulation.
        km: Kilométrage.
        carburant: Énergie : essence, diesel, électrique, gpl...
        prix: Prix demandé dans l'annonce, en euros.
        region: Région où vous habitez, par exemple Bretagne.
        cv: Puissance fiscale (case P.6 de la carte grise).
        modele_prix: Modèle créé avec la commande entrainer. Par défaut, les
            annonces d'exemple sont utilisées.
        verbose: Affiche aussi les messages de log détaillés.
        log_file: Fichier dans lequel écrire aussi les logs.

    Returns:
        Le code de sortie : 0 si tout va bien, 1 en cas d'erreur.
    """
    configurer_logging("INFO" if verbose else "WARNING", log_file)
    logger.info("Commande analyse : %s %s", marque, modele)

    from dealradar.analyse import analyser, rapport
    from dealradar.prix import charger_estimateur

    try:
        estimateur = charger_estimateur(modele_prix) if modele_prix else None
        resultat = analyser(
            marque, modele, annee, km, carburant, prix, region, cv, estimateur
        )
    except (OSError, ValueError) as erreur:
        print(f"Erreur : {erreur}", file=sys.stderr)
        return 1

    print(rapport(resultat))
    return 0

@app.command
def interface() -> int:
    """Ouvre l'interface web dans le navigateur.

    Returns:
        Le code de sortie : 0 si tout va bien, 1 en cas d'erreur.
    """
    if importlib.util.find_spec("streamlit") is None:
        print(
            'Erreur : Streamlit n\'est pas installé. Lancez : pip install -e ".[interface]"',
            file=sys.stderr,
        )
        return 1

    page = Path(__file__).parent / "interface.py"
    commande = [sys.executable, "-m", "streamlit", "run", str(page)]
    options = [
        "--server.address=localhost",  # visible seulement sur cet ordinateur
        "--browser.gatherUsageStats=false",  # n'envoie pas de statistiques
        "--server.showEmailPrompt=false",  # ne demande pas d'adresse e-mail
        "--client.toolbarMode=minimal",
        "--theme.base=light",
        "--theme.primaryColor=#2a78d6",
    ]
    try:
        return subprocess.run(commande + options).returncode
    except KeyboardInterrupt:
        return 0


def main() -> None:
    """Point d'entrée de la commande ``dealradar``."""
    # Sous Windows, évite une erreur avec les emojis si on redirige l'affichage.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(app())