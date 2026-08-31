"""Tests des chargeurs de données (src/) et des fichiers produits."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pandas as pd  # noqa: E402

from src import loaders  # noqa: E402

PROC = ROOT / "data" / "processed"


def test_indicators_dedup():
    ind = loaders.load_indicators()
    assert not ind.duplicated().any(), "lignes dupliquées dans indicators"
    assert ind["Year"].notna().all()


def test_temperatures_complet():
    t = loaders.load_temperatures()
    piv = t.pivot_table(index="ville", columns="mesure", values="valeur", aggfunc="count")
    assert (piv == 84).all().all(), "jeu de températures incomplet (84 mois attendus)"


def test_processed_present():
    attendus = {
        "acces.csv", "renouvelables.csv", "menages_cuisson.csv", "ges_energie.csv",
        "ges_secteur_2018.csv", "coupures.csv", "temperatures.csv", "temp_climatologie.csv",
        "forets.csv", "forets.geojson", "foret_surface.csv", "demographie.csv",
    }
    presents = {p.name for p in PROC.iterdir()}
    assert attendus <= presents, attendus - presents


def test_forets_jointure_id():
    import json
    gj = json.loads((PROC / "forets.geojson").read_text(encoding="utf-8"))
    csv = pd.read_csv(PROC / "forets.csv")
    m = {ft["properties"]["id"]: ft["properties"]["nom"] for ft in gj["features"]}
    assert all(m[r.id] == r.nom for r in csv.itertuples()), "id CSV <-> GeoJSON désalignés"
