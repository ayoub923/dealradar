"""Tests du coût réel."""

import pytest

from dealradar.cout import CoutReel, cout_reel


def test_total():
    cout = CoutReel(achat=10000, carte_grise=300, energie=5000, entretien=4000, revente=6000)
    assert cout.total == 13300


def test_detail_essence():
    cout = cout_reel(10000, 2020, "essence", "Bretagne", 5, duree=1, km_par_an=10000)
    assert cout.achat == 10000
    assert cout.carte_grise == 314
    assert cout.energie == 1285  # 100 x 6,8 litres x 1,89 euro
    assert cout.entretien == 1400
    assert cout.revente == 9100  # 9 % de moins


def test_electrique_moins_cher_a_l_usage():
    essence = cout_reel(15000, 2020, "essence", "Bretagne", 5)
    electrique = cout_reel(15000, 2020, "électrique", "Bretagne", 5)
    assert electrique.total < essence.total


def test_rouler_plus_coute_plus():
    peu = cout_reel(10000, 2020, "diesel", "Corse", 5, km_par_an=5000)
    beaucoup = cout_reel(10000, 2020, "diesel", "Corse", 5, km_par_an=30000)
    assert beaucoup.total > peu.total


@pytest.mark.parametrize(
    ("prix", "duree", "km_par_an"), [(0, 5, 10000), (10000, 0, 10000), (10000, 5, -1)]
)
def test_valeurs_invalides(prix, duree, km_par_an):
    with pytest.raises(ValueError, match="positifs"):
        cout_reel(prix, 2020, "essence", "Bretagne", 5, duree, km_par_an)


def test_carburant_sans_donnees():
    with pytest.raises(ValueError, match="Pas de données"):
        cout_reel(10000, 2020, "hydrogène", "Bretagne", 5)


def test_region_inconnue():
    with pytest.raises(ValueError, match="Région inconnue"):
        cout_reel(10000, 2020, "essence", "Atlantide", 5)