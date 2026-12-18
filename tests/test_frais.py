"""Tests du calcul de la carte grise."""

import logging

import pytest

from dealradar.frais import TARIFS_REGIONS, prix_carte_grise, tarif_region


def test_toutes_les_regions():
    assert len(TARIFS_REGIONS) == 18
    assert all(tarif > 0 for tarif in TARIFS_REGIONS.values())


@pytest.mark.parametrize(
    "region",
    ["Île-de-France", "ile-de-france", "ILE DE FRANCE", " Île de France "],
)
def test_ecriture_de_la_region(region):
    assert tarif_region(region) == 68.95


def test_region_avec_apostrophe():
    assert tarif_region("provence alpes cote d’azur") == 60


def test_region_inconnue():
    with pytest.raises(ValueError, match="Région inconnue"):
        tarif_region("Atlantide")


@pytest.mark.parametrize(
    ("region", "prix"),
    [
        ("Bretagne", 313.76),
        ("Île-de-France", 358.51),
        ("Auvergne-Rhône-Alpes", 228.76),
    ],
)
def test_prix_5_chevaux(region, prix):
    assert prix_carte_grise(region, 5, 2020) == pytest.approx(prix)


def test_limite_des_10_ans():
    # Tarifs 2026 : une voiture de 2016 a 10 ans, une voiture de 2017 en a 9.
    assert prix_carte_grise("Bretagne", 5, 2017) == pytest.approx(313.76)
    assert prix_carte_grise("Bretagne", 5, 2016) == pytest.approx(163.76)


@pytest.mark.parametrize("chevaux", [0, -3])
def test_chevaux_invalides(chevaux):
    with pytest.raises(ValueError, match="positif"):
        prix_carte_grise("Bretagne", chevaux, 2020)


def test_logging(caplog):
    with caplog.at_level(logging.INFO, logger="dealradar"):
        prix_carte_grise("Bretagne", 5, 2020)
    assert "Carte grise calculée" in caplog.text