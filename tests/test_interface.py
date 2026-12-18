"""Tests de l'interface web."""

import importlib.util
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import dealradar
from dealradar.cli import app

PAGE = Path(dealradar.__file__).parent / "interface.py"


@pytest.fixture
def page():
    """Ouvre la page sans navigateur."""
    return AppTest.from_file(str(PAGE), default_timeout=60).run()


def test_la_page_s_affiche(page):
    assert not page.exception
    assert page.title[0].value == "🚗 dealradar"
    assert len(page.metric) == 4
    assert page.markdown[0].value == "Cette voiture d'occasion est-elle une bonne affaire ?"


def test_un_prix_tres_eleve_est_trop_cher(page):
    page.number_input[2].set_value(60_000).run()
    assert "TROP CHER" in page.error[0].value


def test_les_modeles_suivent_la_marque(page):
    page.selectbox[0].set_value("Tesla").run()
    assert not page.exception
    assert page.selectbox[1].options == ["Model 3"]
    assert page.selectbox[2].options == ["electrique"]


def test_streamlit_absent(monkeypatch, capsys):
    monkeypatch.setattr(importlib.util, "find_spec", lambda nom: None)
    assert app(["interface"], result_action="return_value") == 1
    assert "pip install" in capsys.readouterr().err