"""Estimation du juste prix d'une voiture d'occasion par machine learning.

Le modèle est une forêt aléatoire (scikit-learn). Il apprend le lien entre les
caractéristiques d'une voiture et son prix à partir d'un tableau d'annonces.

Avec les annonces d'exemple du package, qui sont simulées, les prix estimés
sont des ordres de grandeur et non de vrais prix de marché.
"""

import logging
from functools import lru_cache
import joblib
import pandas as pd
from sklearn.compose import make_column_transformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder

from dealradar.critair import normaliser_carburant
from dealradar.donnees import charger_annonces
from dealradar.frais import _simplifier

logger = logging.getLogger(__name__)

TEXTES = ["marque", "modele", "carburant"]
NOMBRES = ["annee", "km"]


def _preparer(annonces: pd.DataFrame) -> pd.DataFrame:
    """Écrit les marques, modèles et carburants toujours de la même façon."""
    return annonces.assign(
        marque=annonces["marque"].map(_simplifier),
        modele=annonces["modele"].map(_simplifier),
        carburant=annonces["carburant"].map(normaliser_carburant),
    )


class EstimateurPrix:
    """Modèle qui estime le juste prix d'une voiture.

    Args:
        annonces: Tableau d'annonces sur lequel le modèle apprend, avec les
            colonnes données par :func:`dealradar.donnees.charger_annonces`.
    """

    def __init__(self, annonces: pd.DataFrame) -> None:
        annonces = _preparer(annonces)
        self.voitures_connues = set(
            zip(annonces["marque"], annonces["modele"], annonces["carburant"])
        )
        self._modele = make_pipeline(
            # Le modèle ne comprend que des nombres : OneHotEncoder transforme
            # chaque texte en colonnes de 0 et de 1.
            make_column_transformer(
                (OneHotEncoder(handle_unknown="ignore"), TEXTES),
                remainder="passthrough",
            ),
            RandomForestRegressor(n_estimators=100, min_samples_leaf=2, random_state=42),
        )
        self._modele.fit(annonces[TEXTES + NOMBRES], annonces["prix"])
        logger.info("Modèle de prix entraîné sur %d annonces", len(annonces))

    def estimer(
        self, marque: str, modele: str, annee: int, km: int, carburant: str
    ) -> int:
        """Estime le juste prix d'une voiture.

        Args:
            marque: Marque, par exemple ``"Peugeot"``.
            modele: Modèle, par exemple ``"308"``.
            annee: Année de première mise en circulation.
            km: Kilométrage.
            carburant: Carburant, par exemple ``"essence"``.

        Returns:
            Le prix estimé en euros, arrondi à la dizaine.

        Raises:
            ValueError: Si le kilométrage est négatif, ou si cette voiture
                n'existe pas dans les annonces d'entraînement.
        """
        if km < 0:
            raise ValueError("Le kilométrage ne peut pas être négatif.")

        voiture = (_simplifier(marque), _simplifier(modele), normaliser_carburant(carburant))
        if voiture not in self.voitures_connues:
            raise ValueError(
                f"Voiture inconnue : {marque} {modele} ({carburant}). "
                "Aucune annonce de ce type pour estimer le prix."
            )

        ligne = pd.DataFrame([[*voiture, annee, km]], columns=TEXTES + NOMBRES)
        prix = int(round(self._modele.predict(ligne)[0], -1))
        logger.info("Prix estimé : %s %s %s, %s km -> %s euros", marque, modele, annee, km, prix)
        return prix


def evaluer(annonces: pd.DataFrame) -> dict[str, float]:
    """Mesure la qualité du modèle sur des annonces qu'il n'a jamais vues.

    Le modèle apprend sur 80 % des annonces, puis on compare ses estimations
    aux vrais prix des 20 % restants.

    Args:
        annonces: Tableau d'annonces.

    Returns:
        ``erreur_moyenne`` (en euros) et ``r2`` (1 est le score parfait).
    """
    apprentissage, test = train_test_split(annonces, test_size=0.2, random_state=42)
    estimateur = EstimateurPrix(apprentissage)
    estimations = estimateur._modele.predict(_preparer(test)[TEXTES + NOMBRES])
    scores = {
        "erreur_moyenne": round(float(mean_absolute_error(test["prix"], estimations)), 2),
        "r2": round(float(r2_score(test["prix"], estimations)), 3),
    }
    logger.info("Évaluation du modèle : %s", scores)
    return scores


@lru_cache(maxsize=1)
def estimateur_par_defaut() -> EstimateurPrix:
    """Entraîne le modèle sur les annonces d'exemple, une seule fois.

    Returns:
        Le modèle entraîné, gardé en mémoire pour les appels suivants.
    """
    return EstimateurPrix(charger_annonces())


def estimer_prix(marque: str, modele: str, annee: int, km: int, carburant: str) -> int:
    """Estime le juste prix d'une voiture avec les annonces d'exemple.

    Args:
        marque: Marque, par exemple ``"Peugeot"``.
        modele: Modèle, par exemple ``"308"``.
        annee: Année de première mise en circulation.
        km: Kilométrage.
        carburant: Carburant, par exemple ``"essence"``.

    Returns:
        Le prix estimé en euros.

    Raises:
        ValueError: Si la voiture est inconnue ou le kilométrage négatif.

    Examples:
        >>> prix = estimer_prix("Peugeot", "308", 2017, 87000, "essence")
        >>> 10000 < prix < 15000
        True
    """
    return estimateur_par_defaut().estimer(marque, modele, annee, km, carburant)

def sauvegarder_estimateur(estimateur: EstimateurPrix, chemin: str) -> None:
    """Enregistre un modèle entraîné dans un fichier.

    Args:
        estimateur: Modèle à enregistrer.
        chemin: Fichier de sortie, par exemple ``"modele.joblib"``.
    """
    joblib.dump(estimateur, chemin)
    logger.info("Modèle enregistré dans %s", chemin)


def charger_estimateur(chemin: str) -> EstimateurPrix:
    """Recharge un modèle enregistré par :func:`sauvegarder_estimateur`.

    Attention : n'ouvrez que vos propres fichiers. Un fichier joblib piégé
    peut exécuter du code sur l'ordinateur.

    Args:
        chemin: Fichier du modèle.

    Returns:
        Le modèle, prêt à estimer des prix.

    Raises:
        FileNotFoundError: Si le fichier n'existe pas.
        ValueError: Si le fichier ne contient pas un modèle dealradar.
    """
    estimateur = joblib.load(chemin)
    if not isinstance(estimateur, EstimateurPrix):
        raise ValueError(f"{chemin} ne contient pas un modèle dealradar.")
    logger.info("Modèle chargé depuis %s", chemin)
    return estimateur