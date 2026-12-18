"""Tests du verdict sur une annonce."""

import pytest

from dealradar.affaire import juger_affaire


@pytest.mark.parametrize(
    ("prix_demande", "verdict"),
    [
        (5000, "OFFRE SUSPECTE"),
        (7000, "OFFRE SUSPECTE"),
        (7010, "EXCELLENTE AFFAIRE"),
        (8500, "EXCELLENTE AFFAIRE"),
        (8510, "BONNE AFFAIRE"),
        (9500, "BONNE AFFAIRE"),
        (9510, "PRIX CORRECT"),
        (10000, "PRIX CORRECT"),
        (10500, "PRIX CORRECT"),
        (10510, "TROP CHER"),
        (20000, "TROP CHER"),
    ],
)
def test_verdict(prix_demande, verdict):
    assert juger_affaire(prix_demande, 10000).verdict == verdict


def test_ecart():
    assert juger_affaire(11490, 12650).ecart == -9.2
    assert juger_affaire(11000, 10000).ecart == 10.0


@pytest.mark.parametrize(("prix_demande", "juste_prix"), [(0, 10000), (-5, 10000), (9000, 0)])
def test_prix_invalides(prix_demande, juste_prix):
    with pytest.raises(ValueError, match="positifs"):
        juger_affaire(prix_demande, juste_prix)