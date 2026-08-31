"""Tests fumée du dashboard : chaque page doit s'exécuter sans exception."""

import warnings
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parents[1]
ENTRY = str(ROOT / "dashboard" / "Accueil.py")
VIEWS = [f"views/{n}.py" for n in (
    "home", "electricite", "menages", "ges", "climat",
    "forets", "recommandations", "simulation", "methodo",
)]


def _no_exception(at):
    return at.exception is None or len(at.exception) == 0


def test_router_runs():
    at = AppTest.from_file(ENTRY, default_timeout=120).run()
    assert _no_exception(at)


@pytest.mark.parametrize("page", VIEWS)
def test_page_runs(page):
    at = AppTest.from_file(ENTRY, default_timeout=120).run()
    at.switch_page(page).run()
    assert _no_exception(at), f"{page} : {at.exception}"


def test_simulation_has_results():
    at = AppTest.from_file(ENTRY, default_timeout=120).run()
    at.switch_page("views/simulation.py").run()
    assert _no_exception(at)
    labels = " ".join((x.label or "") for x in at.metric)
    assert "électricité rural" in labels and "Forêt nationale" in labels


def test_electricite_year_selector():
    at = AppTest.from_file(ENTRY, default_timeout=120).run()
    at.switch_page("views/electricite.py").run()
    assert _no_exception(at)
    m = [x.value for x in at.metric if "National" in (x.label or "")]
    assert m and m[0].endswith("%")
