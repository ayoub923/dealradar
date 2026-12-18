"""Analyse complète d'une annonce de voiture d'occasion.

Ce module ne calcule rien lui-même : il rassemble les résultats des autres
modules (prix, verdict, défauts, Crit'Air, carte grise et coût réel).
"""

import logging
from dataclasses import dataclass
from datetime import date

from dealradar.affaire import Affaire, juger_affaire
from dealradar.cout import CoutReel, cout_reel
from dealradar.critair import critair
from dealradar.defauts import Defaut, defauts_connus
from dealradar.prix import EstimateurPrix, estimateur_par_defaut

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Analyse:
    """Résultat complet de l'analyse d'une annonce."""

    voiture: str
    """Description courte de la voiture."""

    prix_demande: int
    """Prix affiché dans l'annonce, en euros."""

    juste_prix: int
    """Prix estimé par le modèle, en euros."""

    affaire: Affaire
    """Écart de prix et verdict."""

    defauts: list[Defaut]
    """Défauts connus à vérifier."""

    vignette: int | None
    """Vignette Crit'Air, ou ``None`` si la voiture n'est pas classée."""

    cout: CoutReel
    """Détail du coût réel sur 5 ans."""


def euros(montant: float) -> str:
    """Écrit un montant à la française.

    Args:
        montant: Montant en euros.

    Returns:
        Le montant avec un espace entre les milliers.

    Examples:
        >>> euros(11490)
        '11 490 €'
    """
    return f"{montant:,.0f} €".replace(",", " ")


def analyser(
    marque: str,
    modele: str,
    annee: int,
    km: int,
    carburant: str,
    prix: int,
    region: str,
    cv: int,
    estimateur: EstimateurPrix | None = None,
) -> Analyse:
    """Analyse une annonce de voiture d'occasion.

    Args:
        marque: Marque, par exemple ``"Peugeot"``.
        modele: Modèle, par exemple ``"308"``.
        annee: Année de première mise en circulation.
        km: Kilométrage.
        carburant: Carburant, par exemple ``"essence"``.
        prix: Prix demandé, en euros.
        region: Région où habite l'acheteur.
        cv: Puissance fiscale, en chevaux.
        estimateur: Modèle de prix à utiliser. Par défaut, celui entraîné sur
            les annonces d'exemple.

    Returns:
        Tous les résultats de l'analyse.

    Raises:
        ValueError: Si une information est invalide ou la voiture inconnue.

    Examples:
        >>> resultat = analyser(
        ...     "Peugeot", "308", 2017, 87000, "essence", 11490, "Bretagne", 6
        ... )
        >>> resultat.vignette
        1
        >>> resultat.voiture
        'Peugeot 308 · 2017 · 87 000 km · essence'
    """
    if annee > date.today().year:
        raise ValueError(f"L'année {annee} est dans le futur.")

    estimateur = estimateur or estimateur_par_defaut()
    juste_prix = estimateur.estimer(marque, modele, annee, km, carburant)
    kilometres = f"{km:,}".replace(",", " ")

    resultat = Analyse(
        voiture=f"{marque} {modele} · {annee} · {kilometres} km · {carburant}",
        prix_demande=prix,
        juste_prix=juste_prix,
        affaire=juger_affaire(prix, juste_prix),
        defauts=defauts_connus(marque, modele, annee, carburant),
        vignette=critair(carburant, annee),
        cout=cout_reel(prix, annee, carburant, region, cv),
    )
    logger.info("Analyse terminée : %s -> %s", resultat.voiture, resultat.affaire.verdict)
    return resultat


def rapport(analyse: Analyse) -> str:
    """Met en forme une analyse pour l'afficher dans le terminal.

    Args:
        analyse: Résultat de :func:`analyser`.

    Returns:
        Le texte à afficher.
    """
    ecart = f"{analyse.affaire.ecart:+.1f} %".replace(".", ",")
    vignette = "non classé" if analyse.vignette is None else analyse.vignette
    lignes = [
        "",
        f"🚗 {analyse.voiture}",
        "─" * 50,
        f"💰 Prix demandé        : {euros(analyse.prix_demande)}",
        f"📊 Juste prix estimé   : {euros(analyse.juste_prix)} (écart : {ecart})",
        f"🎯 Verdict             : {analyse.affaire.verdict}",
        f"🍃 Crit'Air            : {vignette}",
        f"📄 Carte grise         : {euros(analyse.cout.carte_grise)}",
        f"💸 Coût réel sur 5 ans : {euros(analyse.cout.total)}",
    ]
    if analyse.defauts:
        lignes += ["", "🔧 À vérifier avant d'acheter :"]
    for defaut in analyse.defauts:
        lignes.append(f"   - {defaut.titre} (environ {euros(defaut.cout)})")
        lignes.append(f"     {defaut.conseil}")
    lignes += ["", "Estimations indicatives : elles ne remplacent pas un contrôle du véhicule."]
    return "\n".join(lignes)