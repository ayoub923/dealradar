"""Tests unitaires du module dealradar.critair."""

import logging

import pytest

from dealradar.critair import critair, normaliser_carburant


@pytest.mark.parametrize(
    ("annee", "vignette_attendue"),
    [(2020, 1), (2011, 1), (2010, 2), (2006, 2), (2005, 3), (1997, 3), (1996, None)],
)
def test_critair_essence(annee, vignette_attendue):
    assert critair("essence", annee) == vignette_attendue


@pytest.mark.parametrize(
    ("annee", "vignette_attendue"),
    [
        (2020, 2),
        (2011, 2),
        (2010, 3),
        (2006, 3),
        (2005, 4),
        (2001, 4),
        (2000, 5),
        (1997, 5),
        (1996, None),
    ],
)
def test_critair_diesel(annee, vignette_attendue):
    assert critair("diesel", annee) == vignette_attendue


@pytest.mark.parametrize("carburant", ["électrique", "hydrogène"])
def test_zero_emission_sans_annee(carburant):
    assert critair(carburant) == 0


@pytest.mark.parametrize("carburant", ["GPL", "GNV", "hybride rechargeable", "PHEV"])
def test_gaz_et_hybride_rechargeable(carburant):
    assert critair(carburant, 1990) == 1


def test_hybride_classique_comme_essence():
    assert critair("hybride", 2008) == critair("essence", 2008)


@pytest.mark.parametrize(
    ("texte", "attendu"),
    [("Diesel", "diesel"), (" Gazole ", "diesel"), ("ÉLECTRIQUE", "electrique")],
)
def test_normaliser_carburant(texte, attendu):
    assert normaliser_carburant(texte) == attendu


def test_carburant_inconnu():
    with pytest.raises(ValueError, match="Carburant inconnu"):
        critair("charbon", 2010)


def test_annee_obligatoire_pour_diesel():
    with pytest.raises(ValueError, match="année est obligatoire"):
        critair("diesel")


def test_le_calcul_est_journalise(caplog):
    with caplog.at_level(logging.INFO, logger="dealradar"):
        critair("essence", 2015)
    assert "Crit'Air calculée" in caplog.text