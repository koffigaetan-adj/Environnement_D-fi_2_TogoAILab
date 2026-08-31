"""Helpers de visualisation : **Plotly uniquement** : partagés par les notebooks
et le dashboard Streamlit.

- ``apply_theme`` / template ``"togo"`` : mise en forme homogène.
- ``PALETTE`` : couleurs par thème (énergie, forêts, climat, émissions).
- ``save_fig`` : exporte une figure Plotly en PNG (kaleido) + HTML interactif
  dans ``reports/figures/``.
"""

from __future__ import annotations

from pathlib import Path

import plotly.graph_objects as go
import plotly.io as pio

from . import FIGURES

# --- Codes indicateurs Banque Mondiale utiles au défi -----------------------
INDICATORS = {
    # Accès à l'électricité (% population) : 1998-2022
    "elec_total": "EG.ELC.ACCS.ZS",
    "elec_rural": "EG.ELC.ACCS.RU.ZS",
    "elec_urban": "EG.ELC.ACCS.UR.ZS",
    # Accès à une cuisson propre (% population) : 2000-2022
    "cook_total": "EG.CFT.ACCS.ZS",
    "cook_rural": "EG.CFT.ACCS.RU.ZS",
    "cook_urban": "EG.CFT.ACCS.UR.ZS",
    # Énergies renouvelables (% conso finale d'énergie) : 1990-2021
    "renew_share": "EG.FEC.RNEW.ZS",
    # Fiabilité du réseau / coupures (séries courtes, enquêtes entreprises)
    "outage_number": "IC.ELC.OUTG",       # coupures/mois dans les entreprises
    "outage_firms": "IC.ELC.OUTG.ZS",     # % d'entreprises touchées
    "outage_losses": "IC.FRM.OUTG.ZS",    # % de CA perdu (entreprises touchées)
    "elec_access_time": "IC.ELC.TIME",    # délai de raccordement (jours)
    # GES du secteur Énergie (Mt CO2e) : 1970-2022
    "ghg_co2_energy": "EN.GHG.CO2.PI.MT.CE.AR5",
    "ghg_ch4_energy": "EN.GHG.CH4.PI.MT.CE.AR5",
    "ghg_n2o_energy": "EN.GHG.N2O.PI.MT.CE.AR5",
    # Combustible de cuisson principal des ménages (% ménages) : 2014 & 2017
    "cook_wood": "SG.COK.WOOD.ZS",
    "cook_charcoal": "SG.COK.CHCO.ZS",
    "cook_lpg": "SG.COK.LPGN.ZS",
    "cook_electricity": "SG.COK.ELEC.ZS",
    # Forêts & déforestation : 1990-2021
    "forest_area_km2": "AG.LND.FRST.K2",
    "forest_area_pct": "AG.LND.FRST.ZS",
    "co2_deforestation": "EN.GHG.CO2.LU.DF.MT.CE.AR5",  # 2000-2020, Mt CO2e
    # Démographie : 1960-2023
    "pop_total": "SP.POP.TOTL",
    "pop_rural": "SP.RUR.TOTL",
    "pop_rural_pct": "SP.RUR.TOTL.ZS",
}

# Villes du fichier températures, ordonnées Sud -> Nord
VILLES_SUD_NORD = [
    "Lomé", "Tabligbo", "Kouma konda", "Atakpamé", "Sokodé",
    "Sotouboua", "Kara", "Niamtougou", "Mango", "Dapaong",
]

# Région administrative de chaque ville météo (Sud -> Nord)
VILLES_REGION = {
    "Lomé": "Maritime", "Tabligbo": "Maritime",
    "Kouma konda": "Plateaux", "Atakpamé": "Plateaux",
    "Sokodé": "Centrale", "Sotouboua": "Centrale",
    "Kara": "Kara", "Niamtougou": "Kara",
    "Mango": "Savanes", "Dapaong": "Savanes",
}

# Coordonnées approximatives (lat, lon) des villes météo : pour la cartographie
VILLES_COORDS = {
    "Lomé": (6.13, 1.22), "Tabligbo": (6.58, 1.50),
    "Kouma konda": (6.95, 0.58), "Atakpamé": (7.53, 1.13),
    "Sokodé": (8.98, 1.13), "Sotouboua": (8.56, 0.98),
    "Kara": (9.55, 1.19), "Niamtougou": (9.77, 1.10),
    "Mango": (10.36, 0.47), "Dapaong": (10.86, 0.21),
}

# --- Palette thématique ----------------------------------------------------
PALETTE = {
    "energie": "#F2A93B",      # ambre : électricité / énergie
    "energie_fonce": "#B26B00",
    "foret": "#2E7D46",        # vert : forêts / zones protégées
    "foret_clair": "#8CC79A",
    "climat_chaud": "#D64545",  # rouge : températures max
    "climat_froid": "#3B7DD8",  # bleu : températures min
    "emission": "#7A5195",     # violet : GES
    "rural": "#C1666B",
    "urbain": "#4D7EA8",
    "neutre": "#6B7280",
}

SEQ_FORET = ["#E8F3EA", "#B7DCC0", "#7FBF92", "#4CA265", "#2E7D46", "#1B5E20"]

# --- Template Plotly "togo" ---------------------------------------------------
_TOGO_TEMPLATE = go.layout.Template(
    layout=dict(
        font=dict(family="Segoe UI, Roboto, Helvetica, Arial, sans-serif", size=14,
                  color="#22282F"),
        # Titre épinglé tout en haut, légende compacte juste en dessous ; les
        # deux axes en `automargin` -> les titres d'axe (X compris) ne sont
        # jamais rognés, même dans les colonnes étroites du dashboard.
        title=dict(font=dict(size=16), x=0.02, xanchor="left", y=0.98, yanchor="top"),
        colorway=[PALETTE["energie"], PALETTE["foret"], PALETTE["emission"],
                  PALETTE["climat_froid"], PALETTE["climat_chaud"], PALETTE["neutre"]],
        paper_bgcolor="white",
        plot_bgcolor="white",
        xaxis=dict(showgrid=False, zeroline=False, ticks="outside", linecolor="#D0D5DD",
                   automargin=True, title=dict(standoff=6, font=dict(size=12.5))),
        yaxis=dict(showgrid=True, gridcolor="#EDF0F3", zeroline=False, linecolor="#D0D5DD",
                   automargin=True, title=dict(standoff=6, font=dict(size=12.5))),
        legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="left", x=0,
                    font=dict(size=10.5)),
        # bas généreux : les titres d'axe X ne doivent jamais toucher le bord de
        # la carte (qui est en overflow:hidden dans le dashboard).
        margin=dict(l=74, r=28, t=76, b=82),
        hovermode="x unified",
    )
)
pio.templates["togo"] = _TOGO_TEMPLATE
pio.templates.default = "plotly_white+togo"


def apply_theme(fig: go.Figure, title: str | None = None, source: str | None = None) -> go.Figure:
    """Applique le template 'togo' et, si fourni, un titre.

    ``source`` est accepté pour compatibilité mais **n'est plus dessiné** sur la
    figure (l'annotation en pied était rognée selon la taille du rendu). La
    source se met désormais dans la légende texte sous le graphique / la
    diapositive.
    """
    fig.update_layout(template="plotly_white+togo")
    if title is not None:
        fig.update_layout(title_text=title)
    return fig


def save_fig(fig: go.Figure, name: str, subdir: str = "",
             width: int = 1100, height: int = 650, scale: int = 2,
             html: bool = True) -> Path:
    """Enregistre une figure Plotly dans ``reports/figures/`` (PNG + HTML).

    Le PNG nécessite ``kaleido`` (et un Chrome/Edge système). Renvoie le chemin
    du PNG.
    """
    out_dir = FIGURES / subdir if subdir else FIGURES
    out_dir.mkdir(parents=True, exist_ok=True)
    png_path = out_dir / f"{name}.png"
    fig.write_image(png_path, width=width, height=height, scale=scale)
    if html:
        fig.write_html(out_dir / f"{name}.html", include_plotlyjs="cdn",
                       full_html=True)
    return png_path
