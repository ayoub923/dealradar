"""Tests de l'analyse complète et de la commande analyse."""

import logging

import pytest

from dealradar.analyse import analyser, rapport
from dealradar.cli import app
from dealradar.donnees import charger_annonces
from dealradar.prix import EstimateurPrix, sauvegarder_estimateur

VOITURE = {
    "marque": "Peugeot",
    "modele": "308",
    "annee": 2017,
    "km": 87000,
    "carburant": "essence",
    "prix": 11490,
    "region": "Île-de-France",
    "cv": 6,
}


@pytest.fixture(autouse=True)
def remettre_les_logs_a_zero():
    """Après chaque test, on remet les logs dans leur état par défaut."""
    yield
    logger = logging.getLogger("dealradar")
    for handler in list(logger.handlers):
        if not isinstance(handler, logging.NullHandler):
            logger.removeHandler(handler)
            handler.close()
    logger.setLevel(logging.NOTSET)


def lancer(**changements):
    """Lance la commande analyse avec la voiture d'exemple, modifiée ou non."""
    arguments = ["analyse"]
    for nom, valeur in (VOITURE | changements).items():
        arguments += [f"--{nom.replace('_', '-')}", str(valeur)]
    return app(arguments, result_action="return_value")


def test_analyser_rassemble_tout():
    resultat = analyser(**VOITURE)
    assert resultat.prix_demande == 11490
    assert 10000 < resultat.juste_prix < 14000
    assert resultat.vignette == 1
    assert resultat.cout.carte_grise == 427
    assert "PureTech" in resultat.defauts[0].titre


def test_le_prix_change_le_verdict():
    cher = analyser(**VOITURE | {"prix": 20000})
    suspect = analyser(**VOITURE | {"prix": 3000})
    assert cher.affaire.verdict == "TROP CHER"
    assert suspect.affaire.verdict == "OFFRE SUSPECTE"


def test_annee_dans_le_futur():
    with pytest.raises(ValueError, match="futur"):
        analyser(**VOITURE | {"annee": 2999})


def test_rapport_sans_defaut():
    yaris = VOITURE | {"marque": "Toyota", "modele": "Yaris"}
    assert "À vérifier" not in rapport(analyser(**yaris))


def test_commande_analyse(capsys):
    assert lancer() == 0
    affichage = capsys.readouterr().out
    assert "Prix demandé        : 11 490 €" in affichage
    assert "Crit'Air            : 1" in affichage
    assert "PureTech" in affichage


@pytest.mark.parametrize(
    ("changement", "message"),
    [
        ({"marque": "Ferrari"}, "Voiture inconnue"),
        ({"region": "Atlantide"}, "Région inconnue"),
        ({"carburant": "charbon"}, "Carburant inconnu"),
        ({"modele_prix": "absent.joblib"}, "absent.joblib"),
    ],
)
def test_erreurs(capsys, changement, message):
    assert lancer(**changement) == 1
    assert message in capsys.readouterr().err


def test_avec_un_modele_entraine(tmp_path, capsys):
    fichier = tmp_path / "modele.joblib"
    sauvegarder_estimateur(EstimateurPrix(charger_annonces().head(500)), str(fichier))
    assert lancer(modele_prix=fichier) == 0
    assert "Verdict" in capsys.readouterr().out