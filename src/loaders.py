"""Chargement normalisé des 7 sources du défi.

Chaque fonction lit un fichier de ``data/raw`` et renvoie un DataFrame propre.
Les notebooks font l'analyse ; ``01_nettoyage_export.ipynb`` écrit ensuite des
versions consolidées dans ``data/processed`` que le dashboard consomme.
"""

from __future__ import annotations

import pandas as pd

from . import DATA_RAW
from .cleaning import drop_hxl_row, parse_month_year, to_numeric, wkt_to_geometry

FILES = {
    "indicators": "indicators-tgo.csv",
    "temperatures": "observationdata-yvlucze.csv",
    "ges_secteur": "observationdata-xorttne.csv",
    "co2_energie": "emissions-de-dioxyde-de-carbone-co2-du-secteur-de-lenergie-mt-co2e-.csv",
    "renouvelables": "energies-renouvelables-combustibles-et-dechets-de-lenergie-totale-.csv",
    "forets": "file-zones-protegees-forets-classees-23-12-2024-09-53-17.csv",
    "forets_dict": "zones-protegees-forets-classees.csv",
}


def load_indicators() -> pd.DataFrame:
    """Indicateurs Banque Mondiale (long format : 1 ligne = indicateur x année)."""
    df = pd.read_csv(DATA_RAW / FILES["indicators"])
    df = drop_hxl_row(df)
    df["Year"] = pd.to_numeric(df["Year"], errors="coerce").astype("Int64")
    df["Value"] = to_numeric(df["Value"])
    # le fichier source contient ~18 000 lignes strictement dupliquées
    df = df.drop_duplicates()
    return df.dropna(subset=["Year"]).reset_index(drop=True)


def indicator_series(df: pd.DataFrame, code: str) -> pd.DataFrame:
    """Extrait une série (Year, Value) pour un code indicateur donné."""
    out = df.loc[df["Indicator Code"] == code, ["Year", "Value"]]
    return out.dropna().sort_values("Year").reset_index(drop=True)


def load_temperatures() -> pd.DataFrame:
    """Températures mensuelles par ville. Colonnes : date, ville, mesure, valeur."""
    df = pd.read_csv(DATA_RAW / FILES["temperatures"])
    df.columns = [c.strip().lower() for c in df.columns]
    df = df.rename(columns={"libellés": "mesure", "villes": "ville"})
    df["date"] = df["date"].map(parse_month_year)
    df["valeur"] = to_numeric(df["value"])
    return df[["date", "ville", "mesure", "valeur"]].dropna(subset=["date"])


def load_ges_secteur() -> pd.DataFrame:
    """Émissions GES directes 2018 par secteur et par type de gaz (Gg)."""
    df = pd.read_csv(DATA_RAW / FILES["ges_secteur"])
    df.columns = [c.strip().lower() for c in df.columns]
    df["value"] = to_numeric(df["value"])
    return df


def load_co2_energie() -> pd.DataFrame:
    """CO2 du secteur Énergie, série annuelle (Mt CO2e)."""
    df = pd.read_csv(DATA_RAW / FILES["co2_energie"])
    df["date"] = pd.to_numeric(df["date"], errors="coerce").astype("Int64")
    df["value"] = to_numeric(df["value"])
    return df.dropna(subset=["date"]).sort_values("date").reset_index(drop=True)


def load_renouvelables() -> pd.DataFrame:
    """Combustibles renouvelables et déchets (% de l'énergie totale), série annuelle."""
    df = pd.read_csv(DATA_RAW / FILES["renouvelables"])
    df["date"] = pd.to_numeric(df["date"], errors="coerce").astype("Int64")
    df["value"] = to_numeric(df["value"])
    return df.dropna(subset=["date"]).sort_values("date").reset_index(drop=True)


def load_forets(as_geo: bool = False):
    """53 forêts classées / zones protégées.

    ``as_geo=True`` renvoie un GeoDataFrame (EPSG:4326) à partir des WKT.
    """
    df = pd.read_csv(DATA_RAW / FILES["forets"])
    if not as_geo:
        return df
    import geopandas as gpd

    df["geometry"] = wkt_to_geometry(df["geometry"])
    return gpd.GeoDataFrame(df, geometry="geometry", crs="EPSG:4326")


def load_all() -> dict[str, pd.DataFrame]:
    """Charge toutes les sources dans un dict (hors géométries)."""
    return {
        "indicators": load_indicators(),
        "temperatures": load_temperatures(),
        "ges_secteur": load_ges_secteur(),
        "co2_energie": load_co2_energie(),
        "renouvelables": load_renouvelables(),
        "forets": load_forets(),
    }
