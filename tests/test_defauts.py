"""Tests des défauts connus."""

import pytest

from dealradar.critair import CARBURANTS
from dealradar.defauts import _FICHES, defauts_connus


def test_fiches_valides():
    for fiche in _FICHES:
        assert fiche["annee_min"] <= fiche["annee_max"]
        assert fiche["cout"] > 0
        assert fiche["source"].startswith("https://")
        assert fiche["carburant"] is None or fiche["carburant"] in CARBURANTS


def test_defaut_trouve():
    defauts = defauts_connus("Peugeot", "308", 2017, "essence")
    assert len(defauts) == 1
    assert "PureTech" in defauts[0].titre


def test_le_carburant_change_le_defaut():
    defauts = defauts_connus("Peugeot", "308", 2017, "diesel")
    assert "AdBlue" in defauts[0].titre


@pytest.mark.parametrize(
    ("annee", "nombre"), [(2011, 0), (2012, 1), (2016, 1), (2017, 0)]
)
def test_annees_limites(annee, nombre):
    assert len(defauts_connus("Renault", "Clio", annee, "essence")) == nombre


@pytest.mark.parametrize("carburant", ["essence", "diesel"])
def test_defaut_pour_tous_les_carburants(carburant):
    assert "DSG7" in defauts_connus("Volkswagen", "Golf", 2015, carburant)[0].titre


def test_majuscules_et_accents():
    assert defauts_connus("CITROËN", "c3", 2017, "Gazole")


def test_voiture_sans_defaut_enregistre():
    assert defauts_connus("Toyota", "Yaris", 2017, "essence") == []


def test_carburant_inconnu():
    with pytest.raises(ValueError, match="Carburant inconnu"):
        defauts_connus("Peugeot", "308", 2017, "charbon")