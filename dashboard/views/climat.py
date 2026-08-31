"""Page 4 · Climat : températures du Sud au Nord."""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

import numpy as np  # noqa: E402
import plotly.express as px  # noqa: E402
import streamlit as st  # noqa: E402

from _shared import (set_accent, PALETTE, REG_COLORS, apply_theme, export_view,  # noqa: E402
                     fnum, interpret, load, show, source)

set_accent("climat")
from src.viz import VILLES_REGION, VILLES_SUD_NORD  # noqa: E402

st.title(":material/thermostat: Climat : températures du Sud au Nord")
st.caption("Gradient thermique des 10 villes (2013-2019) et lien avec les besoins en énergie.")

temp = load("temperatures.csv")
clim = load("temp_climatologie.csv")
MOIS = ["Jan", "Fév", "Mar", "Avr", "Mai", "Juin", "Juil", "Août", "Sep", "Oct", "Nov", "Déc"]
ordre = list(VILLES_SUD_NORD)

g = temp.groupby(["ordre_sud_nord", "ville", "region", "mesure"]).valeur.mean().unstack().reset_index()
g["amplitude"] = g["max"] - g["min"]
gi = g.set_index("ville")

pic_premousson = clim[clim.mesure == "max"].valeur_moy.max()
delta_nord_cote = gi.loc["Mango", "max"] - gi.loc["Lomé", "max"]
amp_cote, amp_nord = gi.loc["Lomé", "amplitude"], g.amplitude.max()

k1, k2, k3, k4 = st.columns(4)
k1.metric("Côte (Lomé)", fnum(gi.loc['Lomé', 'max'], 0, "°C"), "T° max moyenne")
k2.metric("Savanes (Mango)", fnum(gi.loc['Mango', 'max'], 0, "°C"),
          f"+{fnum(delta_nord_cote)} °C vs la côte")
k3.metric("Pic pré-mousson", f"≈ {fnum(pic_premousson)} °C", "mois le plus chaud, une ville")
k4.metric("Amplitude jour/nuit", f"{fnum(amp_cote, 1)} → {fnum(amp_nord)} °C", "côte → Nord")

st.markdown("<div class='takeaway'>Il fait <b>le plus chaud là où il y a le moins d'électricité</b> : "
            "les Savanes et la Kara cumulent chaleur maximale, accès le plus faible et dépendance au bois la plus forte.</div>",
            unsafe_allow_html=True)

# --- rangée 1 : gradient + amplitude ----------------------------------
c1, c2 = st.columns(2)
with c1:
    fig = px.bar(g.sort_values("ordre_sud_nord"), x="ville", y="max", color="region", text_auto=".1f",
                 category_orders={"ville": ordre}, color_discrete_map=REG_COLORS,
                 labels={"max": "T° maximale moyenne (°C)", "ville": "Sud  →  Nord", "region": ""})
    fig.update_yaxes(range=[25, 37])
    apply_theme(fig, "Gradient thermique Sud → Nord")
    fig.add_annotation(x="Kouma konda", y=29.1, text="altitude<br>(plateau Danyi)", showarrow=True, arrowhead=2, ay=-45, font=dict(size=10))
    show(fig)
    interpret(
        "Ce que montre le graphique",
        "la température maximale moyenne des 10 villes, rangées du littoral (gauche) aux Savanes "
        "(droite). Montée <b>quasi continue de ~32 °C à ~35 °C</b> : le Nord est structurellement "
        "plus chaud. Seule <b>Kouma-Konda</b> fait exception (~29 °C), refroidie par l'altitude du "
        "plateau Danyi : utile pour rappeler que le relief compte autant que la latitude.",
    )
with c2:
    fig = px.bar(g.sort_values("ordre_sud_nord"), x="ville", y="amplitude", color="region", text_auto=".1f",
                 category_orders={"ville": ordre}, color_discrete_map=REG_COLORS,
                 labels={"amplitude": "Écart T°max − T°min (°C)", "ville": "Sud  →  Nord", "region": ""})
    apply_theme(fig, "Amplitude jour / nuit : continentalité")
    show(fig)
    interpret(
        "Ce que montre le graphique",
        "l'écart entre la température maximale et la minimale moyennes : l'amplitude diurne. Elle "
        "passe de <b>~7 °C sur la côte</b> (l'océan tempère jour et nuit) à <b>12-13 °C au "
        "Centre et au Nord</b> (continentalité). Concrètement : au Nord, après-midis brûlants et "
        "nuits fraîches d'harmattan : deux besoins de confort thermique opposés dans la même "
        "journée, tous deux non couverts sans électricité.",
    )

# --- rangée 2 : heatmap + saisonnalité par région -------------------
c3, c4 = st.columns([3, 2])
with c3:
    hm = clim[clim.mesure == "max"].pivot_table(index="ordre_sud_nord", columns="mois", values="valeur_moy")
    vord = clim[["ordre_sud_nord", "ville"]].drop_duplicates().set_index("ordre_sud_nord")["ville"]
    hm.index = [vord[i] for i in hm.index]
    hm = hm.iloc[::-1]
    fig = px.imshow(hm, x=MOIS, color_continuous_scale="YlOrRd", aspect="auto", text_auto=".0f",
                    labels=dict(color="T°max (°C)"))
    apply_theme(fig, "Température maximale : ville × mois")
    fig.update_layout(yaxis_title="")
    show(fig)
    interpret(
        "Comment lire cette carte de chaleur",
        "chaque ligne est une ville (Nord en haut), chaque colonne un mois ; plus c'est rouge, plus "
        "il fait chaud. On voit nettement la <b>bande verticale de février-mars</b> (pic "
        "pré-mousson) qui traverse tout le pays, et qui est <b>la plus intense et la plus longue au "
        "Nord</b>. Le <b>creux de juillet-août</b> correspond à la mousson. La demande de "
        "rafraîchissement est donc très saisonnière : elle culmine juste avant les pluies.",
    )
with c4:
    cr = clim.assign(region=lambda x: x.ville.map(VILLES_REGION))
    cr = cr[cr.mesure == "max"].groupby(["region", "mois"], as_index=False).valeur_moy.mean()
    cr["mois_lbl"] = cr.mois.map(lambda m: MOIS[m - 1])
    fig = px.line(cr, x="mois_lbl", y="valeur_moy", color="region", color_discrete_map=REG_COLORS,
                  category_orders={"mois_lbl": MOIS}, labels={"valeur_moy": "T° max moyenne (°C)", "mois_lbl": "", "region": ""})
    apply_theme(fig, "Cycle annuel : pic de mars")
    show(fig)
    interpret(
        "Ce que montre le graphique",
        "le cycle annuel moyen des maximales, agrégé par région. Deux régimes distincts : au "
        "<b>Sud</b> (Maritime, Plateaux), <b>double bosse</b> en mars et en novembre encadrant le "
        "creux de mousson ; au <b>Nord</b> (Savanes, Kara), <b>un seul pic aigu</b> au printemps "
        "puis un plateau chaud qui dure toute la saison sèche. Les besoins énergétiques de "
        "climatisation suivent ces courbes.",
    )

st.divider()

# --- rangée 3 : évolution + demande de froid -----------------------
c5, c6 = st.columns(2)
with c5:
    ann = temp.groupby(["annee", "mesure"], as_index=False).valeur.mean()
    ann["mesure"] = ann.mesure.map({"max": "T° max", "min": "T° min"})
    fig = px.line(ann, x="annee", y="valeur", color="mesure", markers=True,
                  color_discrete_map={"T° max": PALETTE["climat_chaud"], "T° min": PALETTE["climat_froid"]},
                  labels={"valeur": "°C (moyenne nationale)", "annee": "", "mesure": ""})
    pentes = {}
    for mes, sub in ann.groupby("mesure"):
        sl = np.polyfit(sub.annee, sub.valeur, 1)[0]
        pentes[mes] = sl
        fig.add_annotation(x=2019, y=sub.valeur.iloc[-1],
                           text=f"{'+' if sl >= 0 else '−'}{fnum(abs(sl), 2)} °C/an",
                           showarrow=False, xshift=42, font=dict(size=10))
    fig.update_yaxes(range=[20, 35])
    apply_theme(fig, "Évolution 2013-2019 (série courte)")
    show(fig)
    interpret(
        "Ce que montre le graphique",
        "la moyenne nationale des maximales et des minimales, année par année, avec la pente "
        f"estimée. Les <b>maximales sont quasi stables</b> ({'+' if pentes['T° max'] >= 0 else '−'}"
        f"{fnum(abs(pentes['T° max']), 2)} °C/an) ; les <b>minimales montrent un léger "
        f"réchauffement</b> ({'+' if pentes['T° min'] >= 0 else '−'}{fnum(abs(pentes['T° min']), 2)} "
        "°C/an, soit des nuits plus chaudes). <b>7 ans, c'est "
        "trop court</b> pour parler de tendance climatique : le bruit interannuel domine. On note "
        "le signal, cohérent avec le réchauffement sahélien, sans en tirer de conclusion.",
    )
with c6:
    hot = (clim[clim.mesure == "max"]
           .loc[clim[clim.mesure == "max"].groupby("ville").valeur_moy.idxmax()]
           .assign(region=lambda x: x.ville.map(VILLES_REGION)))
    fig = px.bar(hot.sort_values("valeur_moy", ascending=False), x="ville", y="valeur_moy", color="region",
                 text_auto=".0f", color_discrete_map=REG_COLORS,
                 labels={"valeur_moy": "T°max du mois le plus chaud (°C)", "ville": "", "region": ""})
    fig.update_yaxes(range=[30, 41])
    apply_theme(fig, "Où la demande de rafraîchissement est la plus forte")
    show(fig)
    interpret(
        "Ce que montre le graphique",
        "la température du <b>mois le plus chaud</b> de chaque ville, classée par ordre décroissant. "
        "En tête : <b>Mango, Dapaong (Savanes) et Kara</b>, entre 38 et 40 °C. Or ce sont exactement "
        "les régions où l'accès à l'électricité est le plus faible et la dépendance au bois la plus "
        "forte. <b>Le besoin de froid est maximal là où le réseau est absent</b> : et là où le "
        "gisement solaire est le meilleur.",
    )

st.divider()
st.subheader("Comparer deux villes")
duo = st.multiselect("Choisissez 2 à 4 villes", ordre, default=["Lomé", "Dapaong"],
                     max_selections=4, key="climat_duo")
if len(duo) >= 2:
    cc = clim[(clim.mesure == "max") & (clim.ville.isin(duo))].copy()
    cc["mois_lbl"] = cc.mois.map(lambda m: MOIS[m - 1])
    fig = px.line(cc, x="mois_lbl", y="valeur_moy", color="ville", markers=True,
                  category_orders={"mois_lbl": MOIS, "ville": duo},
                  labels={"valeur_moy": "T° max moyenne (°C)", "mois_lbl": "", "ville": ""})
    apply_theme(fig, "Cycle annuel comparé (T° maximale)")
    show(fig)
    ecs = (clim[(clim.mesure == "max") & (clim.ville.isin(duo))]
           .groupby("ville").valeur_moy.agg(["mean", "min", "max"]).round(1))
    interpret("Lecture",
              "superposition des climatologies mensuelles. Sur l'année, l'écart de température "
              f"maximale moyenne entre <b>{duo[0]}</b> ({fnum(ecs.loc[duo[0], 'mean'], 1)} °C) et "
              f"<b>{duo[1]}</b> ({fnum(ecs.loc[duo[1], 'mean'], 1)} °C) est de "
              f"<b>{fnum(abs(ecs.loc[duo[0], 'mean'] - ecs.loc[duo[1], 'mean']), 1)} °C</b> ; il se creuse "
              "surtout en saison sèche (déc-mars) et se referme pendant la mousson.")
    vue = cc[["ville", "mois", "mois_lbl", "valeur_moy"]].rename(columns={"valeur_moy": "tmax_moy_c"})
    export_view(vue, "climat_villes_comparees.csv",
                caption=f"Climatologie mensuelle (T° max) des villes comparées : {', '.join(duo)}.")
else:
    st.info("Sélectionnez au moins deux villes.")

st.markdown("<div class='takeaway'>Besoins non couverts au Nord : ventilation, <b>chaîne du froid</b> médicale et "
            "alimentaire, confort nocturne d'harmattan. Or le Nord, le plus ensoleillé, offre la <b>meilleure "
            "ressource solaire</b> : l'offre potentielle coïncide avec le besoin.</div>", unsafe_allow_html=True)
source("Relevés mensuels 10 villes (observationdata-yvlucze) · moyennes 2013-2019")
