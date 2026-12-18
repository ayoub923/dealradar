"""Tests du chargement des annonces."""

import pytest

from dealradar.critair import CARBURANTS
from dealradar.donnees import COLONNES, charger_annonces


def test_annonces_exemple():
    annonces = charger_annonces()
    assert len(annonces) == 2000
    assert tuple(annonces.columns) == COLONNES


def test_annonces_exemple_valides():
    annonces = charger_annonces()
    assert not annonces.isna().any().any()
    assert (annonces["prix"] > 0).all()
    assert (annonces["km"] >= 0).all()
    assert set(annonces["carburant"]) <= set(CARBURANTS)


def test_modele_reste_du_texte():
    annonces = charger_annonces()
    assert "308" in set(annonces["modele"])


def test_fichier_personnel(tmp_path):
    fichier = tmp_path / "annonces.csv"
    fichier.write_text(
        "marque,modele,annee,km,carburant,prix\nPeugeot,308,2017,87000,essence,11490\n",
        encoding="utf-8",
    )
    annonces = charger_annonces(str(fichier))
    assert len(annonces) == 1
    assert annonces.loc[0, "modele"] == "308"


def test_colonne_manquante(tmp_path):
    fichier = tmp_path / "annonces.csv"
    fichier.write_text("marque,modele\nPeugeot,308\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Colonnes manquantes : annee, km"):
        charger_annonces(str(fichier))


def test_fichier_introuvable():
    with pytest.raises(FileNotFoundError):
        charger_annonces("fichier_qui_n_existe_pas.csv")