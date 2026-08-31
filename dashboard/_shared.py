"""Éléments partagés par toutes les pages du dashboard Défi 2 Togo AILab."""

from __future__ import annotations

import base64
import json
import sys
from contextlib import contextmanager
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

from src.viz import PALETTE, SEQ_FORET, apply_theme  # noqa: E402

PROC = ROOT / "data" / "processed"

REG_COLORS = {"Maritime": "#8CC79A", "Plateaux": "#4CA265", "Centrale": "#2E7D46",
              "Kara": "#C08A2E", "Savanes": "#D64545"}

# --- Identité ----------------------------------------------------------------
APP_TITLE = "Togo · Énergie, Climat & Forêts"

ASSETS = ROOT / "dashboard" / "assets"
FAVICON = ASSETS / "favicon.png"            # armoiries recadrées carré (onglet navigateur)
LOGO = ASSETS / "togo_armoiries.png"        # armoiries pleine hauteur (barre latérale)

AUTHOR_NAME = "Gaëtan Adjaï"
GITHUB_URL = "https://github.com/koffigaetan-adj"
LINKEDIN_URL = "https://www.linkedin.com/in/gaetanadjai/"
REPO_URL = "https://github.com/koffigaetan-adj/Environnement_D-fi_2_TogoAILab"
PPTX_URL = "https://canva.link/wf65lgpc2p7e9bu"   # rapport d'analyse (présentation en ligne)

# Hauteur unique pour tous les graphiques (hors cartes)
CHART_H = 360

# Accent de couleur par page (titre + filet des blocs de lecture)
ACCENTS = {
    "accueil": "#047592", "electricite": "#E39A1F", "menages": "#8C6239",
    "ges": "#7A5195", "climat": "#D64545", "forets": "#2E7D46",
    "recommandations": "#047592", "simulation": "#0A8FA8", "methodo": "#5B6B6A",
}

_ARMS_URI = "data:image/png;base64," + base64.b64encode(FAVICON.read_bytes()).decode()

_SPLASH = f"""
<div class="splash">
  <img src="{_ARMS_URI}" alt="">
  <span class="t">Togo · Énergie,<br>Climat &amp; Forêts</span>
</div>
"""


def _togo_svg_uri() -> str:
    """Silhouette du Togo en data-URI SVG (filigrane du bandeau d'accueil)."""
    gj = json.loads((ROOT / "data" / "togo_boundary.geojson").read_text(encoding="utf-8"))
    geom = gj["features"][0]["geometry"]
    polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    xs = [p[0] for poly in polys for ring in poly for p in ring]
    ys = [p[1] for poly in polys for ring in poly for p in ring]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    sc = 100.0 / max(x1 - x0, y1 - y0)
    d = ""
    for poly in polys:
        for ring in poly:
            pts = [f"{(p[0]-x0)*sc:.2f},{(y1-p[1])*sc:.2f}" for p in ring]
            d += "M" + "L".join(pts) + "Z"
    svg = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {(x1-x0)*sc:.1f} {(y1-y0)*sc:.1f}'>"
           f"<path d='{d}' fill='%23ffffff'/></svg>")
    return "data:image/svg+xml;utf8," + svg.replace("#", "%23").replace("<", "%3C").replace(">", "%3E")


_TOGO_SVG_URI = _togo_svg_uri()

_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@500;600;700&family=Inter:wght@400;500;600&display=swap');

/* Polices : Poppins pour les titres et les menus, Inter pour le corps */
:root { --accent: #044E56; }
html, body, [class*="css"], .stMarkdown, p, li, td, th, label, input, button,
[data-testid="stMetricValue"], [data-testid="stMetricLabel"], [data-testid="stCaptionContainer"] {
    font-family: 'Inter', system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
}
h1, h2, h3, h4, [data-testid="stHeading"] {
    font-family: 'Poppins', system-ui, 'Segoe UI', sans-serif !important;
    letter-spacing: -.01em;
}
[data-testid="stMain"] h1, [data-testid="stMain"] [data-testid="stHeading"] h1 { color: var(--accent); }

/* Écran de chargement (fond #006A4E + armoiries + titre) */
.splash {
    position: fixed; inset: 0; z-index: 100000;
    background: rgba(0, 106, 78, 0.94);
    backdrop-filter: blur(4px); -webkit-backdrop-filter: blur(4px);
    display: flex; align-items: center; justify-content: center; gap: 16px;
    animation: splashout .5s ease .7s forwards;
}
.splash img { height: 56px; width: auto; }
.splash .t {
    font-family: 'Poppins', sans-serif; color: #FFFFFF;
    font-size: 1.45rem; font-weight: 700; line-height: 1.2;
}
@keyframes splashout { to { opacity: 0; visibility: hidden; } }

/* Bandeau natif Streamlit : même dégradé que le cadre d'accueil (.hero) + flou */
[data-testid="stHeader"] {
    height: 2.8rem;
    background: linear-gradient(110deg, rgba(0,109,90,.86) 0%,
                rgba(4,117,146,.86) 60%, rgba(10,143,168,.86) 100%);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
}
[data-testid="stHeader"] button, [data-testid="stHeader"] svg {
    color: #FFFFFF !important; fill: #FFFFFF !important;
}

/* Barre latérale NON repliable.
   1) On masque le bouton « replier » (flèche dans l'en-tête).
   2) On neutralise la poignée de redimensionnement du bord droit.
   3) On force la barre à rester ouverte et à pleine largeur même si un
      repli est déclenché : ainsi personne ne peut se retrouver bloqué. */
[data-testid="stSidebarCollapseButton"],
[data-testid="stSidebarHeader"] button,
section[data-testid="stSidebar"] button[kind="headerNoPadding"],
button[aria-label="Close sidebar"],
button[aria-label="Collapse sidebar"] { display: none !important; }

section[data-testid="stSidebar"] > span,
section[data-testid="stSidebar"] [style*="col-resize"] {
    display: none !important; pointer-events: none !important;
}

section[data-testid="stSidebar"],
section[data-testid="stSidebar"][aria-expanded="false"] {
    min-width: 240px !important;
    transform: none !important;
    margin-left: 0 !important;
    left: 0 !important;
    visibility: visible !important;
}

[data-testid="stMain"] .block-container { padding-top: 3rem; }

section[data-testid="stSidebar"] > div:first-child {
    background: #006A4E;
}
section[data-testid="stSidebar"] * { color: #EAF7F4 !important; }
section[data-testid="stSidebar"] a:hover { color: #FFFFFF !important; }
h2, h3 { color: #044E56; }

/* Logo (armoiries) + nom du site juste à côté */
[data-testid="stSidebarHeader"] {
    display: flex !important; flex-direction: row !important;
    align-items: center; justify-content: flex-start; gap: 12px;
    padding: 12px 14px 10px;
    border-bottom: 1px solid rgba(255,255,255,.20);
}
[data-testid="stSidebarHeader"] > * { flex: 0 0 auto; margin: 0 !important; }
[data-testid="stSidebarHeader"] [data-testid="stLogoSpacer"] { display: none !important; }
[data-testid="stLogo"], [data-testid="stSidebarLogo"], [data-testid="stSidebarHeader"] img,
[data-testid="stLogo"] img, [data-testid="stSidebarLogo"] img {
    height: 40px !important; width: auto !important; max-width: none !important;
}
/* Le logo ET le nom du site pointent vers l'accueil. Streamlit ne rend
   l'élément cliquable `stLogoLink` que hors de la page d'accueil ; sur
   l'accueil, le logo est un simple <div> et le nom est posé sur l'en-tête.
   On force le même alignement (flex + centré) dans les deux cas. */
[data-testid="stSidebarHeader"] [data-testid="stLogoLink"],
[data-testid="stSidebarHeader"] > div:not([data-testid="stLogoSpacer"]) {
    display: flex !important; flex-direction: row !important;
    align-items: center; gap: 12px; cursor: pointer; text-decoration: none;
}
[data-testid="stSidebarHeader"] img { display: block; }
[data-testid="stSidebarHeader"] [data-testid="stLogoLink"]::after,
[data-testid="stSidebarHeader"]:not(:has([data-testid="stLogoLink"]))::after {
    content: "Togo \\00B7 \\00C9nergie,\\A Climat & For\\00EAts";
    white-space: pre-line;
    font-family: 'Poppins', system-ui, 'Segoe UI', sans-serif;
    font-size: .84rem; font-weight: 700; line-height: 1.22;
    color: #FFFFFF;
}
/* --- Menu de navigation (barre latérale) --- */
[data-testid="stSidebarNav"] { padding: 8px 6px 6px 6px; }
[data-testid="stSidebarNav"] ul { gap: 2px; }
[data-testid="stSidebarNav"] a {
    border-radius: 9px;
    padding: 8px 12px !important;
    transition: background .12s ease;
}
[data-testid="stSidebarNav"] a span,
[data-testid="stSidebarNav"] a p { color: #EAF7F4 !important; }
/* Police Poppins sur le libellé uniquement : surtout PAS sur l'icône
   (span.stIconMaterial), sinon la ligature Material se transforme en texte. */
[data-testid="stSidebarNav"] a span:not([data-testid="stIconMaterial"]),
[data-testid="stSidebarNav"] a p {
    font-family: 'Poppins', system-ui, 'Segoe UI', sans-serif !important;
    font-size: .85rem !important;
    font-weight: 500 !important;
    letter-spacing: .01em;
}
[data-testid="stSidebarNav"] a:hover { background: rgba(255,255,255,.13); }
/* Élément actif : pastille claire, texte + icône en vert Togo */
[data-testid="stSidebarNav"] a[aria-current="page"],
[data-testid="stSidebarNav"] a[aria-current="page"]:hover { background: #FAFBFC; }
[data-testid="stSidebarNav"] a[aria-current="page"] span,
[data-testid="stSidebarNav"] a[aria-current="page"] p {
    color: #006A4E !important; font-weight: 700 !important;
}
[data-testid="stSidebarNav"] a [data-testid="stIconMaterial"] {
    font-family: 'Material Symbols Rounded' !important;
    color: #EAF7F4 !important; font-size: 1.15rem !important;
}
[data-testid="stSidebarNav"] a[aria-current="page"] [data-testid="stIconMaterial"] {
    color: #006A4E !important;
}
[data-testid="stSidebarNavSeparator"] { display: none !important; }
section[data-testid="stSidebar"] .stMarkdown,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] p { color: #EAF7F4 !important; }

/* Signature poussée tout en bas de la barre latérale */
[data-testid="stSidebarContent"] {
    display: flex; flex-direction: column; min-height: 100%;
}
[data-testid="stSidebarUserContent"] { margin-top: auto; }

/* Cartes KPI : style épuré, sans barre latérale */
[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #E4EAE9;
    border-radius: 14px;
    padding: 18px 20px 16px 20px;
    box-shadow: 0 1px 2px rgba(4,79,86,.05), 0 6px 18px rgba(4,79,86,.05);
}
[data-testid="stMetricLabel"] p {
    font-size: .82rem; font-weight: 600; letter-spacing: .02em;
    text-transform: uppercase; color: #6B7C7A;
}
[data-testid="stMetricValue"] { color: #044E56; font-weight: 750; font-size: 1.9rem; }
[data-testid="stMetricDelta"] svg { display: none; }
[data-testid="stMetricDelta"] { color: #5B6B6A; font-size: .84rem; }

/* Slider « frise chronologique » : le rouge Streamlit vire vers l'accent
   chaud de la page (hue-rotate préserve la limite rempli / non-rempli ;
   le gris de la piste, désaturé, n'est pas affecté). */
[data-testid="stSlider"] [data-baseweb="slider"] {
    filter: hue-rotate(30deg) saturate(.82) brightness(.92);
}
[data-testid="stSlider"] [role="slider"] { box-shadow: none !important; }
[data-testid="stSliderThumbValue"] { font-weight: 700; }

/* Chaque graphique dans une carte, comme les KPI (pas de barre de défilement) */
[data-testid="stPlotlyChart"] {
    background: #FFFFFF;
    border: 1px solid #E4EAE9;
    border-radius: 14px;
    padding: 8px 10px 8px 10px;
    box-shadow: 0 1px 2px rgba(4,79,86,.05), 0 6px 18px rgba(4,79,86,.04);
    overflow-x: hidden;   /* pas de scroll horizontal, mais on ne rogne pas les titres d'axe */
}
[data-testid="stPlotlyChart"] > div, .js-plotly-plot, .plot-container { overflow-x: hidden !important; }

.hero {
    position: relative; overflow: hidden;
    background: linear-gradient(110deg, #006D5A 0%, #047592 60%, #0A8FA8 100%);
    color: #FFFFFF; border-radius: 16px; padding: 28px 34px; margin-bottom: 8px;
}
.hero::after {   /* silhouette du Togo en filigrane, entièrement dans le cadre */
    content: ""; position: absolute; top: 14px; bottom: 14px; right: 26px; width: 120px;
    background: url("__TOGO_SVG__") no-repeat center right; background-size: contain;
    opacity: .14; pointer-events: none;
}
.hero > * { position: relative; z-index: 1; }
.hero h1 { color: #FFFFFF !important; margin: 0 0 6px 0; font-size: 2.0rem; }
.hero p { color: #E4F6F2; margin: 0; font-size: 1.05rem; line-height: 1.5; }
.hero .badge {
    display: inline-block; margin-top: 12px; padding: 4px 12px; border-radius: 999px;
    background: rgba(255,255,255,.15); font-size: .82rem; letter-spacing: .02em;
}
.takeaway {
    background: #F5FAF9; border: 1px solid #E1EDEA; border-radius: 10px;
    padding: 6px 16px; margin-bottom: 10px;
}
.takeaway b { color: #044E56; }

/* Panneau « Exporter cette vue » (bas de chaque page d'analyse) */
.export-note { display: flex; flex-direction: column; gap: 2px; padding: 2px 0; }
.export-note .t {
    font-family: 'Poppins', sans-serif; font-weight: 600; font-size: .92rem; color: #044E56;
}
.export-note .d { font-size: .82rem; line-height: 1.4; color: #6B7C7A; }
[data-testid="stDownloadButton"] button {
    border-radius: 10px;
    border: 1px solid var(--accent);
    color: var(--accent);
    background: #FFFFFF;
    background: color-mix(in srgb, var(--accent) 6%, #FFFFFF);
    font-weight: 600;
    transition: background .12s ease, color .12s ease;
}
[data-testid="stDownloadButton"] button p { font-weight: 600; }
[data-testid="stDownloadButton"] button [data-testid="stIconMaterial"] { color: var(--accent); }
[data-testid="stDownloadButton"] button:hover {
    background: var(--accent); color: #FFFFFF; border-color: var(--accent);
}
[data-testid="stDownloadButton"] button:hover [data-testid="stIconMaterial"] { color: #FFFFFF; }

/* Bloc « lecture détaillée » sous un graphique */
.reading {
    border-left: 3px solid var(--accent);
    background: #FAFCFC;
    padding: 10px 16px;
    margin: 4px 0 22px 0;
    font-size: .92rem; line-height: 1.6; color: #33403F;
}
.reading .lead { font-weight: 700; color: var(--accent); font-family: 'Poppins', sans-serif; }
.reading b { color: #044E56; }

/* Signature en bas de la barre latérale */
.sidebar-footer {
    margin-top: 28px; padding-top: 14px;
    border-top: 1px solid rgba(255,255,255,.28);
    font-size: .82rem; line-height: 1.55;
}
.sidebar-footer a { color: #FFFFFF !important; text-decoration: underline; }
.sidebar-footer .muted { opacity: .8; }
.sidebar-footer .pb { display: block; margin-top: 8px; font-size: .74rem; opacity: .7; }
</style>
"""

_FOOTER = f"""
<div class="sidebar-footer">
  <span class="muted">Data Challenge organisé par <b>Togo AI&nbsp;Lab</b>.</span><br><br>
  Réalisé par <b>{AUTHOR_NAME}</b><br>
  <a href="{GITHUB_URL}" target="_blank" rel="noopener">GitHub</a>
  &nbsp;·&nbsp;
  <a href="{LINKEDIN_URL}" target="_blank" rel="noopener">LinkedIn</a>
</div>
"""


def boot() -> None:
    """Configuration + habillage globaux : appelé une fois par le routeur (`Accueil.py`)."""
    st.set_page_config(page_title=APP_TITLE, page_icon=str(FAVICON), layout="wide",
                       initial_sidebar_state="expanded")
    try:
        st.logo(str(LOGO), size="large")
    except TypeError:  # anciennes versions sans paramètre size
        st.logo(str(LOGO))
    st.markdown(_CSS.replace("__TOGO_SVG__", _TOGO_SVG_URI), unsafe_allow_html=True)
    st.markdown(_SPLASH, unsafe_allow_html=True)
    st.sidebar.markdown(_FOOTER, unsafe_allow_html=True)


def set_accent(page: str) -> None:
    """Fixe la couleur d'accent (titre + filet des lectures) pour la page courante."""
    color = ACCENTS.get(page, "#044E56")
    st.markdown(f"<style>:root {{ --accent: {color}; }}</style>", unsafe_allow_html=True)


def export_view(df: pd.DataFrame, name: str, *, caption: str,
                label: str = "Télécharger le CSV") -> None:
    """Panneau de téléchargement du tableau courant, déjà filtré par les contrôles
    de la page. Interaction transverse : présente sur toutes les pages d'analyse."""
    st.write("")
    with st.container(border=True):
        left, right = st.columns([0.66, 0.34], vertical_alignment="center")
        left.markdown(
            f"<div class='export-note'><span class='t'>Exporter cette vue</span>"
            f"<span class='d'>{caption}</span></div>", unsafe_allow_html=True)
        right.download_button(label, df.to_csv(index=False).encode("utf-8-sig"),
                              file_name=name, mime="text/csv",
                              icon=":material/download:", key=f"exp_{name}",
                              use_container_width=True)


def interpret(lead: str, body: str) -> None:
    """Bloc de lecture détaillée sous un graphique (titre + analyse)."""
    st.markdown(f"<div class='reading'><span class='lead'>{lead} :</span> {body}</div>",
                unsafe_allow_html=True)


@contextmanager
def card():
    """Encadre un groupe graphique + légende dans une carte, comme les KPI."""
    with st.container(border=True):
        yield


def fnum(x, decimals: int = 0, unit: str = "") -> str:
    """Format français : espace comme séparateur de milliers, virgule décimale."""
    s = f"{x:,.{decimals}f}".replace(",", " ").replace(".", ",")
    return f"{s} {unit}".strip() if unit else s


def download_buttons() -> None:
    """Boutons de téléchargement des 12 fichiers `data/processed/`."""
    files = sorted(PROC.glob("*.csv")) + sorted(PROC.glob("*.geojson"))
    cols = st.columns(3)
    for i, p in enumerate(files):
        cols[i % 3].download_button(
            p.name, p.read_bytes(), file_name=p.name,
            mime="application/json" if p.suffix == ".geojson" else "text/csv",
            icon=":material/download:", key=f"dl_{p.name}",
        )


@st.cache_data(show_spinner=False)
def load(name: str) -> pd.DataFrame:
    path = PROC / name
    if not path.exists():
        st.error(
            f"Fichier introuvable : `data/processed/{name}`.\n\n"
            "Le dossier `data/processed/` doit être présent dans le dépôt "
            "(il n'est plus ignoré par `.gitignore`). Générez-le avec "
            "`notebooks/01_nettoyage_export.ipynb` puis validez-le, ou "
            "vérifiez qu'il a bien été poussé sur le dépôt déployé."
        )
        st.stop()
    return pd.read_csv(path)


@st.cache_data(show_spinner=False)
def geojson() -> dict:
    """GeoJSON des forêts ; ``feature.id`` = ``properties.id`` (clé de jointure avec forets.csv)."""
    gj = json.loads((PROC / "forets.geojson").read_text(encoding="utf-8"))
    for ft in gj["features"]:
        ft["id"] = int(ft["properties"]["id"])
    return gj


@st.cache_data(show_spinner=False)
def foret_points() -> pd.DataFrame:
    """Centroïdes des 53 forêts (pour des marqueurs lisibles sur la carte)."""
    from shapely.geometry import shape

    gj = geojson()
    rows = []
    for ft in gj["features"]:
        c = shape(ft["geometry"]).centroid
        p = ft["properties"]
        rows.append({"id": int(p["id"]), "lon": c.x, "lat": c.y, "nom": p["nom"],
                     "region": p["region"], "superficie_km2": p["superficie_km2"]})
    return pd.DataFrame(rows)


def source(txt: str) -> None:
    st.caption(f"Source : {txt}")


_PLOTLY_CONFIG = {"displayModeBar": False, "scrollZoom": False, "doubleClick": False}


def show(fig, **kwargs) -> None:
    kwargs.setdefault("width", "stretch")
    cfg = {**_PLOTLY_CONFIG, **kwargs.pop("config", {})}
    if fig.layout.height is None:            # hauteur unique pour tous les graphiques
        fig.update_layout(height=CHART_H)
    st.plotly_chart(fig, config=cfg, **kwargs)


@st.cache_data(show_spinner=False)
def _togo_outline():
    """Contour national du Togo (polygone embarqué, aucune dépendance réseau).

    Renvoie (rings, bbox) : liste de rings [(lon, lat), ...] et (lonmin, latmin,
    lonmax, latmax).
    """
    gj = json.loads((ROOT / "data" / "togo_boundary.geojson").read_text(encoding="utf-8"))
    geom = gj["features"][0]["geometry"]
    polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    rings, xs, ys = [], [], []
    for poly in polys:
        for ring in poly:
            rings.append(ring)
            xs += [p[0] for p in ring]
            ys += [p[1] for p in ring]
    return rings, (min(xs), min(ys), max(xs), max(ys))


def togo_map(df, gj, *, color, title, height=560, **px_kwargs):
    """Carte du Togo : contour national **embarqué** + forêts en choroplèthe.

    Aucun fond de carte ni topojson distant : la silhouette du pays vient du
    fichier ``data/togo_boundary.geojson``. Fonctionne hors ligne.
    """
    rings, (lonmin, latmin, lonmax, latmax) = _togo_outline()

    fig = px.choropleth(df, geojson=gj, locations="id", color=color,
                        projection="mercator", **px_kwargs)
    fig.update_traces(marker_line_color="#3F5E5E", marker_line_width=0.6,
                      selector=dict(type="choropleth"))

    lon, lat = [], []
    for ring in rings:
        lon += [p[0] for p in ring] + [None]
        lat += [p[1] for p in ring] + [None]
    outline = go.Scattergeo(lon=lon, lat=lat, mode="lines", fill="toself",
                            fillcolor="#EFEBE0", line=dict(color="#4E7373", width=1.8),
                            hoverinfo="skip", showlegend=False, name="Togo")
    fig.add_trace(outline)
    fig.data = (fig.data[-1],) + fig.data[:-1]  # contour sous les forêts

    mx, my = 0.12, 0.15
    fig.update_geos(visible=False, projection_type="mercator", bgcolor="rgba(0,0,0,0)",
                    lonaxis_range=[lonmin - mx, lonmax + mx],
                    lataxis_range=[latmin - my, latmax + my],
                    domain=dict(x=[0, 1], y=[0.12, 1.0]))  # bande du bas réservée à la légende
    fig.update_layout(
        margin=dict(l=6, r=6, t=48, b=8), height=height,
        title_text=title, title_font_size=17, paper_bgcolor="white", geo_bgcolor="white",
        legend=dict(orientation="h", yanchor="bottom", y=0, x=0.5, xanchor="center",
                    bgcolor="rgba(255,255,255,.7)"),
    )
    return fig
