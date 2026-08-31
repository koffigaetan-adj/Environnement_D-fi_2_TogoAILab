"""Accueil du dashboard Défi 2 Togo AILab."""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from _shared import (PALETTE, apply_theme, fnum, interpret, load, set_accent,  # noqa: E402
                     show, source)

set_accent("accueil")

acces = load("acces.csv")
demo = load("demographie.csv")
foret = load("foret_surface.csv")
menages = load("menages_cuisson.csv")

elec = acces[acces.indicateur == "electricite"].pivot(index="annee", columns="zone", values="valeur")
cuis = acces[acces.indicateur == "cuisson_propre"].pivot(index="annee", columns="zone", values="valeur")
d22 = demo[demo.annee == 2022].iloc[0]
sans_elec_rural = d22.population_rurale * (1 - elec.loc[2022, "rural"] / 100)
sans_elec_tot = sans_elec_rural + (d22.population_totale - d22.population_rurale) * (1 - elec.loc[2022, "urbain"] / 100)
lig17 = menages[menages.combustible.isin(["bois", "charbon_de_bois"]) & (menages.annee == 2017)].part_menages_pct.sum()
perte_an = foret.perte_cumulee_km2.iloc[-1] / (foret.annee.iloc[-1] - foret.annee.iloc[0])
part_rural_sans_elec = 100 * sans_elec_rural / sans_elec_tot
TOGO_LAND_KM2 = 54_385   # terres émergées (Banque Mondiale AG.LND.TOTL.K2)
foret_pct0 = 100 * foret.surface_km2.iloc[0] / TOGO_LAND_KM2
foret_pct1 = 100 * foret.surface_km2.iloc[-1] / TOGO_LAND_KM2

# --- bandeau (inchangé) --------------------------------------------------
st.markdown(
    """
    <div class="hero">
      <p>Électrifier les villages, développer les énergies propres et protéger les forêts classées.<br>
      <b>Le fil rouge de ce diagnostic : le déficit est rural, concentré au Nord, et il se paie sur la forêt.</b></p>
      <span class="badge">Environnement | Défi 2</span>
    </div>
    """,
    unsafe_allow_html=True,
)
st.write("")

# --- 4 indicateurs de tête --------------------------------------------
c1, c2, c3, c4 = st.columns(4)
c1.metric("Accès à l'électricité", fnum(elec.loc[2022, 'national'], unit="%"),
          f"villes {fnum(elec.loc[2022, 'urbain'], unit='%')}  ·  villages {fnum(elec.loc[2022, 'rural'], unit='%')}")
c2.metric("Sans électricité", fnum(sans_elec_tot / 1e6, 1, "M"),
          f"{fnum(part_rural_sans_elec)} % vivent dans les villages")
c3.metric("Ménages au bois / charbon", fnum(lig17, unit="%"),
          f"cuisson propre rurale : {fnum(cuis.loc[2022, 'rural'], 1)} %")
c4.metric("Forêt perdue depuis 1990", f"−{fnum(foret.perte_cumulee_km2.iloc[-1])} km²",
          f"≈ {fnum(perte_an)} km²/an  ·  {fnum(foret_pct0)} % → {fnum(foret_pct1)} % du territoire")
source("Banque Mondiale (accès, population, forêt) · enquêtes ménages 2017")

st.divider()

# --- graphique signature + messages clés -----------------------------
left, right = st.columns([3, 2], gap="large")

with left:
    st.subheader("La même fracture ville / village, sur les deux fronts")
    pairs = [("Électricité", elec.loc[2022, "rural"], elec.loc[2022, "urbain"]),
             ("Cuisson propre", cuis.loc[2022, "rural"], cuis.loc[2022, "urbain"])]
    fig = go.Figure()
    for i, (label, r, u) in enumerate(pairs):
        fig.add_scatter(x=[r, u], y=[label, label], mode="lines",
                        line=dict(color="#D0D5DD", width=7), showlegend=False, hoverinfo="skip")
        fig.add_scatter(x=[r], y=[label], mode="markers+text", marker=dict(size=22, color=PALETTE["rural"]),
                        text=[f"{fnum(r, 1)} %"], textposition="bottom center", name="Villages", showlegend=(i == 0))
        fig.add_scatter(x=[u], y=[label], mode="markers+text", marker=dict(size=22, color=PALETTE["urbain"]),
                        text=[f"{fnum(u)} %"], textposition="top center", name="Villes", showlegend=(i == 0))
    fig.update_xaxes(range=[-6, 106], ticksuffix=" %", title="% de la population · 2022")
    apply_theme(fig)
    show(fig)
    interpret(
        "Comment lire ce graphique",
        "chaque barre grise relie le taux des villages (point rouge) à celui des villes (point "
        "bleu). Plus la barre est longue, plus la fracture est grande : <b>~72 points</b> pour "
        "l'électricité, <b>~23 points</b> pour la cuisson propre. Sur les deux sujets, le point "
        "rouge est bloqué tout à gauche : le retard rural est le même partout.",
    )

with right:
    st.subheader("5 messages clés")
    CLES = [
        ("#E39A1F", f"{fnum(part_rural_sans_elec)} %", "des personnes sans électricité vivent dans les villages"),
        ("#8C6239", "9/10", "ménages cuisinent au bois ou au charbon de bois"),
        ("#2E7D46", "75 %", "de « renouvelable » = en réalité du bois de feu"),
        ("#D64545", f"−{fnum(perte_an)} km²/an", "de forêt : 5 % du réseau protégé, chaque année"),
        ("#7A5195", "~27 %", "des émissions viennent de l'énergie (en CO₂e), pas 6 %"),
    ]
    for col, big, txt in CLES:
        st.markdown(
            f"<div style='display:flex;gap:12px;align-items:baseline;background:#F7FAFA;"
            f"border:1px solid #E4EAE9;border-radius:10px;padding:9px 15px;margin-bottom:8px'>"
            f"<span style='font-family:Poppins,sans-serif;font-weight:700;font-size:1.1rem;"
            f"color:{col};min-width:96px'>{big}</span>"
            f"<span style='font-size:.9rem;color:#33403F'>{txt}</span></div>",
            unsafe_allow_html=True,
        )

st.divider()

# --- navigation par cartes cliquables --------------------------------
st.subheader("Explorer le diagnostic")
NAV = [
    ("views/electricite.py", ":material/bolt:", "Accès électricité",
     "villes vs villages · population sans accès · fiabilité · objectif 2030"),
    ("views/menages.py", ":material/local_fire_department:", "Énergie des ménages",
     "combustible de cuisson · fracture rurale · impact sur la forêt"),
    ("views/ges.py", ":material/factory:", "Émissions GES",
     "par secteur · masse vs CO₂-équivalent · secteur électrique"),
    ("views/climat.py", ":material/thermostat:", "Climat",
     "gradient Sud → Nord · saisonnalité · comparateur de villes"),
    ("views/forets.py", ":material/forest:", "Forêts protégées",
     "carte du Togo des 53 aires · recherche · vulnérabilité régionale"),
    ("views/recommandations.py", ":material/flag:", "Recommandations",
     "5 axes stratégiques détaillés · cibles et indicateurs 2030"),
    ("views/simulation.py", ":material/trending_up:", "Simulation 2030",
     "curseurs d'effort · « au fil de l'eau » vs « avec effort »"),
    ("views/methodo.py", ":material/menu_book:", "Méthodologie",
     "sources · chaîne de traitement · limites · téléchargements · code"),
]
for i in range(0, len(NAV), 4):
    cols = st.columns(4)
    for col, (path, icon, titre, desc) in zip(cols, NAV[i:i + 4]):
        with col.container(border=True):
            st.page_link(path, label=f"**{titre}**", icon=icon)
            st.caption(desc)
