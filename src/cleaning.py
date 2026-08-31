"""Fonctions de nettoyage transverses aux différentes sources."""

from __future__ import annotations

import re

import pandas as pd

_MONTH_RE = re.compile(r"^(?P<year>\d{4})M(?P<month>\d{1,2})$")


def parse_month_year(value: str) -> pd.Timestamp | pd.NaT:
    """Convertit un identifiant type '2013M1' en Timestamp (2013-01-01)."""
    if not isinstance(value, str):
        return pd.NaT
    m = _MONTH_RE.match(value.strip())
    if not m:
        return pd.NaT
    return pd.Timestamp(year=int(m.group("year")), month=int(m.group("month")), day=1)


def drop_hxl_row(df: pd.DataFrame) -> pd.DataFrame:
    """Supprime une éventuelle ligne de tags HXL (première cellule commençant par '#')."""
    if len(df) and str(df.iloc[0, 0]).startswith("#"):
        return df.iloc[1:].reset_index(drop=True)
    return df


def to_numeric(series: pd.Series) -> pd.Series:
    """Force en numérique en gérant virgules décimales et chaînes vides."""
    return pd.to_numeric(
        series.astype(str).str.replace(",", ".", regex=False).str.strip(),
        errors="coerce",
    )


_YEAR_RE = re.compile(r"(1[6-9]\d{2}|20[0-2]\d)")


def parse_annee_creation(series: pd.Series) -> pd.Series:
    """Extrait une année (1600-2029) d'une colonne texte très sale.

    Gère 'Nsp', 'Nps', 'Jadis', '', etc. -> ``NaN`` (Int64 nullable).
    """
    years = series.astype(str).str.extract(_YEAR_RE, expand=False)
    return pd.to_numeric(years, errors="coerce").astype("Int64")


def wkt_to_geometry(series: pd.Series):
    """Parse une colonne de WKT (MULTIPOLYGON ...) en géométries shapely."""
    from shapely import wkt

    return series.apply(lambda s: wkt.loads(s) if isinstance(s, str) and s.strip() else None)
