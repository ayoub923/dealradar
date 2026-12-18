"""Tests de la commande entrainer et de l'enregistrement du modèle."""

import logging

import joblib
import pytest

from dealradar.cli import app
from dealradar.donnees import charger_annonces
from dealradar.prix import charger_estimateur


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


def lancer(*arguments):
    return app(["entrainer", *map(str, arguments)], result_action="return_value")


def test_entrainer_puis_recharger(tmp_path, capsys):
    annonces = tmp_path / "annonces.csv"
    modele = tmp_path / "modele.joblib"
    charger_annonces().head(300).to_csv(annonces, index=False)

    assert lancer(annonces, modele) == 0
    assert "Annonces utilisées : 300" in capsys.readouterr().out

    estimateur = charger_estimateur(str(modele))
    assert estimateur.estimer("Peugeot", "308", 2017, 87000, "essence") > 0


def test_annonces_incompletes_ignorees(tmp_path, capsys):
    tableau = charger_annonces().head(100).astype({"prix": "float"})
    tableau.loc[0, "prix"] = None
    annonces = tmp_path / "annonces.csv"
    tableau.to_csv(annonces, index=False)

    assert lancer(annonces, tmp_path / "modele.joblib") == 0
    assert "Annonces utilisées : 99" in capsys.readouterr().out


def test_trop_peu_d_annonces(tmp_path, capsys):
    annonces = tmp_path / "annonces.csv"
    charger_annonces().head(5).to_csv(annonces, index=False)
    assert lancer(annonces, tmp_path / "modele.joblib") == 1
    assert "au moins 20 annonces" in capsys.readouterr().err


def test_fichier_introuvable(tmp_path, capsys):
    assert lancer(tmp_path / "absent.csv", tmp_path / "modele.joblib") == 1
    assert "Erreur" in capsys.readouterr().err


def test_fichier_qui_n_est_pas_un_modele(tmp_path):
    fichier = tmp_path / "autre.joblib"
    joblib.dump([1, 2, 3], fichier)
    with pytest.raises(ValueError, match="ne contient pas un modèle"):
        charger_estimateur(str(fichier))