"""Tests de l'estimation du juste prix."""

import pytest

from dealradar.donnees import charger_annonces
from dealradar.prix import estimateur_par_defaut, estimer_prix, evaluer


def test_qualite_du_modele():
    scores = evaluer(charger_annonces())
    assert scores["r2"] > 0.9
    assert scores["erreur_moyenne"] < 1500


def test_voiture_recente_plus_chere():
    ancienne = estimer_prix("Renault", "Clio", 2012, 100000, "essence")
    recente = estimer_prix("Renault", "Clio", 2022, 100000, "essence")
    assert recente > ancienne


def test_kilometrage_eleve_moins_cher():
    peu_roule = estimer_prix("Peugeot", "308", 2017, 60000, "diesel")
    beaucoup_roule = estimer_prix("Peugeot", "308", 2017, 220000, "diesel")
    assert beaucoup_roule < peu_roule


def test_majuscules_accents_et_synonymes():
    reference = estimer_prix("Citroen", "C3", 2015, 90000, "diesel")
    assert estimer_prix("CITROËN", "c3", 2015, 90000, "Gazole") == reference


def test_modele_entraine_une_seule_fois():
    assert estimateur_par_defaut() is estimateur_par_defaut()


@pytest.mark.parametrize(
    ("marque", "modele", "carburant"),
    [("Ferrari", "F40", "essence"), ("Tesla", "Model 3", "diesel")],
)
def test_voiture_inconnue(marque, modele, carburant):
    with pytest.raises(ValueError, match="Voiture inconnue"):
        estimer_prix(marque, modele, 2020, 50000, carburant)


def test_kilometrage_negatif():
    with pytest.raises(ValueError, match="négatif"):
        estimer_prix("Renault", "Clio", 2018, -10, "essence")