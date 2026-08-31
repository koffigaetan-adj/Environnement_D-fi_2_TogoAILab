"""Page 3 · Émissions de gaz à effet de serre."""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

import pandas as pd  # noqa: E402
import plotly.express as px  # noqa: E402
import streamlit as st  # noqa: E402

from _shared import (set_accent, PALETTE, apply_theme, export_view, fnum,  # noqa: E402
                     interpret, load, show, source)

set_accent("ges")

st.title(":material/factory: Émissions de gaz à effet de serre")
st.caption("Le secteur de l'énergie face à l'agriculture / forêts, l'industrie et les déchets : inventaire national 2018.")

gs = load("ges_secteur_2018.csv")
ge = load("ges_energie.csv")

SECT = {
    "Agriculture, Foresterie et autres Affectations des Terres (AFAT)": "AFAT (agriculture, forêts)",
    "Procédés Industriels et Utilisation des Produits (PIUP)": "Industrie (PIUP)",
    "Energie": "Énergie", "Déchets": "Déchets",
}
gs["secteur_court"] = gs.secteur.map(SECT).fillna(gs.secteur)
GWP = {"Dioxyde de carbone (CO2)": 1, "Méthane (CH4)": 28, "Protoxyde d’azote (N2O)": 265}
w = gs[gs.gaz.isin(GWP) & (gs.secteur != "Total")].copy()
w["co2e"] = w.apply(lambda r: r.valeur_gg * GWP[r.gaz], axis=1)
agg = w.groupby("secteur_court", as_index=False).co2e.sum()
agg["part"] = 100 * agg.co2e / agg.co2e.sum()
masse_energie = gs[(gs.secteur == "Energie") & (gs.gaz == "Total")].part_pct.iloc[0]
co2e_energie = agg.loc[agg.secteur_court == "Énergie", "part"].iloc[0]
top_masse = gs[(gs.gaz == "Total") & (gs.secteur != "Total")].sort_values("part_pct").iloc[-1]

k1, k2, k3, k4 = st.columns(4)
k1.metric("Poste n°1 (masse)", f"{top_masse.secteur_court.split(' (')[0]} : {fnum(top_masse.part_pct)} %",
          "déforestation, feux, sols")
k2.metric("Part énergie : masse", fnum(masse_energie, unit="%"))
k3.metric("Part énergie : en CO₂e", f"~{fnum(co2e_energie)} %", "GWP 100 ans")
k4.metric("CO₂ du secteur électrique", f"{fnum(ge[ge.gaz == 'CO2'].valeur_mt_co2e.iloc[-1], 2)} Mt",
          "2022 · négligeable")

st.markdown("<div class='takeaway'>« 6 % pour l'énergie » vient d'une addition de masses de gaz différents. "
            "En <b>impact climatique réel (CO₂-équivalent), l'énergie pèse ~27 %</b> : pas un enjeu mineur.</div>",
            unsafe_allow_html=True)

# --- rangée 1 : masse déclarée vs CO2e ----------------------------------
c1, c2 = st.columns(2)
with c1:
    s = gs[(gs.gaz == "Total") & (gs.secteur != "Total")].sort_values("valeur_gg")
    s = s.assign(lbl=s.part_pct.map(lambda v: f"{fnum(v, 1)} %"))
    fig = px.bar(s, x="valeur_gg", y="secteur_court", orientation="h", text="lbl",
                 labels={"valeur_gg": "Masse brute déclarée (Gg, 2018)", "secteur_court": ""})
    fig.update_traces(marker_color=PALETTE["neutre"], textposition="outside")
    apply_theme(fig, "Par secteur : masse brute de gaz")
    show(fig)
    interpret(
        "Ce que montre le graphique",
        "la part de chaque secteur telle qu'elle figure dans l'inventaire national 2018, en "
        "<b>masse brute de gaz</b>. L'<b>AFAT écrase tout (88 %)</b>, l'énergie n'apparaît qu'à 6 %. "
        "Mais ce total additionne des tonnes de CO₂, de CH₄ et de N₂O comme si elles avaient le même "
        "effet : ce qui est faux. Le graphique de droite corrige ce biais.",
    )
with c2:
    d2 = agg.sort_values("co2e").assign(lbl=lambda x: x.part.map(lambda v: f"{fnum(v)} %"))
    fig = px.bar(d2, x="co2e", y="secteur_court", orientation="h", text="lbl",
                 labels={"co2e": "CO₂-équivalent (Gg, GWP 100 ans)", "secteur_court": ""})
    fig.update_traces(marker_color=PALETTE["climat_chaud"], textposition="outside")
    apply_theme(fig, "Par secteur : en CO₂-équivalent")
    show(fig)
    interpret(
        "Ce que montre le graphique",
        "les mêmes données, recalculées en <b>CO₂-équivalent</b> avec les facteurs GIEC AR5 "
        "(CH₄ × 28, N₂O × 265). Le classement se resserre brutalement : <b>AFAT ~42 %, "
        "Industrie ~31 %, Énergie ~27 %</b>. L'énergie, marginale en apparence, devient le "
        "<b>troisième poste</b> : parce qu'elle émet proportionnellement plus de méthane et de "
        "protoxyde d'azote, des gaz bien plus réchauffants que le CO₂.",
    )

# --- rangée 2 : gaz par secteur + 6 vs 27 -----------------------------
c3, c4 = st.columns([3, 2])
with c3:
    g = gs[(gs.gaz != "Total") & (gs.secteur != "Total")].copy()
    gc = {"Dioxyde de carbone (CO2)": "CO₂", "Méthane (CH4)": "CH₄", "Protoxyde d’azote (N2O)": "N₂O"}
    g["gaz_court"] = g.gaz.map(gc)
    fig = px.bar(g, x="secteur_court", y="valeur_gg", color="gaz_court", barmode="stack",
                 category_orders={"secteur_court": ["AFAT (agriculture, forêts)", "Industrie (PIUP)", "Énergie", "Déchets"]},
                 color_discrete_map={"CO₂": PALETTE["neutre"], "CH₄": PALETTE["energie"], "N₂O": PALETTE["emission"]},
                 labels={"valeur_gg": "Masse (Gg)", "secteur_court": "", "gaz_court": ""})
    apply_theme(fig, "Quels gaz, dans quels secteurs ?")
    show(fig)
    interpret(
        "Ce que montre le graphique",
        "la composition en gaz de chaque secteur (barres empilées, en masse). L'<b>AFAT</b> est "
        "presque uniquement du <b>CO₂</b> (déforestation, feux, sols). L'<b>Énergie</b> et "
        "l'<b>Industrie</b> ont une part de <b>CH₄ et N₂O</b> bien plus élevée : c'est précisément "
        "ce qui, une fois converti en CO₂e, fait remonter leur poids climatique.",
    )
with c4:
    cmp = pd.DataFrame({"méthode": ["Masse\ndéclarée", "CO₂e\n(GWP100)"], "p": [masse_energie, co2e_energie]})
    fig = px.bar(cmp, x="méthode", y="p", text_auto=".0f",
                 labels={"p": "Part du secteur Énergie (%)", "méthode": ""})
    fig.update_traces(marker_color=[PALETTE["neutre"], PALETTE["climat_chaud"]])
    apply_theme(fig, "Le poids de l'énergie selon la méthode")
    show(fig)
    interpret(
        "Ce que montre le graphique",
        "le poids du <b>seul secteur Énergie</b>, calculé de deux façons : <b>6 %</b> en masse "
        "brute de gaz, <b>~27 %</b> en impact climatique réel. Un facteur <b>4,5</b> entre les deux. "
        "Conclusion : présenter l'énergie comme un enjeu mineur (« seulement 6 % ») est une erreur "
        "de lecture ; l'inventaire gagnerait à être publié directement en CO₂e.",
    )

st.divider()

# --- rangée 3 : secteur électrique dans le temps --------------------
co2 = ge[ge.gaz == "CO2"]
fig = px.area(co2, x="annee", y="valeur_mt_co2e",
              labels={"valeur_mt_co2e": "CO₂ du secteur électrique (Mt CO₂e)", "annee": ""})
fig.update_traces(line_color=PALETTE["emission"], fillcolor="rgba(122,81,149,0.15)")
pk = co2.loc[co2.valeur_mt_co2e.idxmax()]
fig.add_annotation(x=pk.annee, y=pk.valeur_mt_co2e, text=f"pic {fnum(pk.valeur_mt_co2e, 2)} Mt ({int(pk.annee)})",
                   showarrow=True, arrowhead=2, ay=-25)
apply_theme(fig, "Émissions de CO₂ de la production d'électricité (1970-2022)")
show(fig)
interpret(
    "Ce que montre le graphique",
    "les émissions de CO₂ de la <b>production d'électricité</b> seule, sur un demi-siècle. Le niveau "
    "reste faible en absolu (~<b>0,24 Mt/an</b>, pic à 0,5 Mt en 2016), mais la courbe est "
    "<b>orientée à la hausse</b> avec le recours aux centrales thermiques. Le message : l'électricité "
    "n'est pas encore un problème climatique au Togo : c'est la <b>fenêtre</b> pour verrouiller un "
    "mix solaire <i>avant</i> que le parc thermique ne s'installe durablement.",
)
vue = (gs[(gs.gaz == "Total") & (gs.secteur != "Total")][["secteur_court", "valeur_gg", "part_pct"]]
       .merge(agg.rename(columns={"co2e": "co2e_gg", "part": "part_co2e_pct"}), on="secteur_court", how="left")
       .round(2))
export_view(vue, "ges_masse_vs_co2e.csv",
            caption="Émissions 2018 par secteur : masse brute déclarée vs CO₂-équivalent recalculé (GWP 100 ans).")

source("Inventaire GES national 2018 (observationdata-xorttne) · Banque Mondiale EN.GHG.CO2.PI.MT.CE.AR5 · facteurs GWP100 GIEC AR5")
