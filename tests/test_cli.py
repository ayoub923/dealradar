"""Tests de l'interface en ligne de commande."""

import logging

import pytest

from dealradar.cli import app


@pytest.fixture(autouse=True)
def remettre_les_logs_a_zero():
    """Après chaque test, on remet les logs du package dans leur état par défaut."""
    yield
    logger = logging.getLogger("dealradar")
    for handler in list(logger.handlers):
        if not isinstance(handler, logging.NullHandler):
            logger.removeHandler(handler)
            handler.close()
    logger.setLevel(logging.NOTSET)


def test_critair_diesel(capsys):
    code = app(["critair", "diesel", "2009"], result_action="return_value")
    assert code == 0
    assert "Vignette Crit'Air : 3" in capsys.readouterr().out


def test_critair_electrique_sans_annee(capsys):
    code = app(["critair", "électrique"], result_action="return_value")
    assert code == 0
    assert "Vignette Crit'Air : 0" in capsys.readouterr().out


def test_vehicule_non_classe(capsys):
    app(["critair", "diesel", "1990"], result_action="return_value")
    assert "non classé" in capsys.readouterr().out


def test_carburant_inconnu_renvoie_une_erreur(capsys):
    code = app(["critair", "charbon", "2010"], result_action="return_value")
    assert code == 1
    assert "Carburant inconnu" in capsys.readouterr().err


def test_option_log_file(tmp_path):
    fichier = tmp_path / "dealradar.log"
    app(
        ["critair", "essence", "2015", "--verbose", "--log-file", str(fichier)],
        result_action="return_value",
    )
    contenu = fichier.read_text(encoding="utf-8")
    assert "Crit'Air calculée" in contenu