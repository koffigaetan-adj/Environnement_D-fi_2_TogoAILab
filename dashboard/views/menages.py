"""Page 2 · Énergie des ménages."""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

import pandas as pd  # noqa: E402
import plotly.express as px  # noqa: E402
import streamlit as st  # noqa: E402

from _shared import (set_accent, PALETTE, apply_theme, export_view, fnum,  # noqa: E402
                     interpret, load, show, source)

set_accent("menages")

st.title(":material/local_fire_department: Énergie des ménages")
st.caption("Dépendance au bois de chauffe et au charbon de bois pour la cuisson, et lien avec le recul des forêts.")

menages = load("menages_cuisson.csv")
acces = load("acces.csv")
renou = load("renouvelables.csv")
foret = load("foret_surface.csv")
demo = load("demographie.csv")

lig = menages[menages.combustible.isin(["bois", "charbon_de_bois"])].groupby("annee").part_menages_pct.sum()
cp = acces[acces.indicateur == "cuisson_propre"].pivot(index="annee", columns="zone", values="valeur")
perte_an = foret.perte_cumulee_km2.iloc[-1] / (foret.annee.iloc[-1] - foret.annee.iloc[0])
AN_ENQ = int(menages.annee.max())          # dernière enquête ménages (2017)
AN_CP = int(cp.index.max())                # dernière année cuisson propre (2022)


def cmb(name, an=AN_ENQ):
    """Part des ménages (%) pour un combustible et une année donnés."""
    return menages[(menages.combustible == name) & (menages.annee == an)].part_menages_pct.sum()


elec_rural_now = acces[(acces.indicateur == "electricite") & (acces.zone == "rural")
                       & (acces.annee == AN_CP)].valeur.iloc[0]

k1, k2, k3, k4 = st.columns(4)
k1.metric("Ménages au bois / charbon", fnum(lig.loc[AN_ENQ], unit="%"), f"en {AN_ENQ}")
k2.metric("GPL / gaz", fnum(cmb("gpl_gaz"), unit="%"), f"électricité : {fnum(cmb('electricite'), 1)} %")
k3.metric("Cuisson propre : villages", fnum(cp.loc[AN_CP, 'rural'], 1, "%"),
          f"villes {fnum(cp.loc[AN_CP, 'urbain'])} %")
k4.metric("Recul de la forêt", f"~{fnum(perte_an)} km²/an",
          f"−{fnum(foret.perte_cumulee_km2.iloc[-1])} km² depuis 1990")

st.markdown("<div class='takeaway'>La transition de la cuisson <b>n'a pas commencé hors des villes</b> : le "
            f"milieu rural a un meilleur accès à l'électricité ({fnum(elec_rural_now)} %) qu'à une cuisson "
            f"propre ({fnum(cp.loc[AN_CP, 'rural'], 1)} %).</div>", unsafe_allow_html=True)

# --- rangée 1 : combustible + agrégat ligneux -----------------------------
lib = {"bois": "Bois de chauffe", "charbon_de_bois": "Charbon de bois", "gpl_gaz": "GPL / gaz", "electricite": "Électricité"}
c1, c2 = st.columns([3, 2])
with c1:
    m = menages.assign(combustible=lambda x: x.combustible.map(lib))
    fig = px.bar(m, x="annee", y="part_menages_pct", color="combustible", barmode="group", text_auto=".1f",
                 category_orders={"combustible": list(lib.values())},
                 color_discrete_map={"Bois de chauffe": "#5B3A1E", "Charbon de bois": "#8C6239",
                                     "GPL / gaz": PALETTE["energie"], "Électricité": PALETTE["urbain"]},
                 labels={"part_menages_pct": "% des ménages", "annee": "", "combustible": ""})
    fig.update_xaxes(tickvals=[2014, 2017])
    apply_theme(fig, "Combustible de cuisson principal des ménages")
    show(fig)
    an0 = int(menages.annee.min())
    interpret(
        "Ce que montre le graphique",
        "la répartition des ménages selon leur combustible de cuisson <i>principal</i>, aux deux "
        f"seules enquêtes disponibles ({an0} et {AN_ENQ}). Le <b>bois de chauffe</b> progresse même "
        f"({fnum(cmb('bois', an0))} → {fnum(cmb('bois'))} %), le <b>charbon de bois</b> recule "
        f"légèrement ({fnum(cmb('charbon_de_bois', an0))} → {fnum(cmb('charbon_de_bois'))} %) : un simple "
        f"transfert à l'intérieur du bois-énergie, pas une sortie. Le <b>GPL</b> stagne autour de "
        f"{fnum((cmb('gpl_gaz', an0) + cmb('gpl_gaz')) / 2)} %, l'<b>électricité</b> est quasi nulle. "
        "En trois ans, la structure n'a pas bougé.",
    )
with c2:
    agg = pd.DataFrame({"annee": lig.index.astype(str), "Bois + charbon de bois": lig.values})
    fig = px.bar(agg, x="annee", y="Bois + charbon de bois", text_auto=".0f",
                 labels={"Bois + charbon de bois": "% des ménages", "annee": ""})
    fig.update_traces(marker_color="#5B3A1E")
    fig.update_yaxes(range=[0, 100])
    apply_theme(fig, "Cuisiner au bois-énergie")
    show(fig)
    interpret(
        "Ce que montre le graphique",
        "bois + charbon de bois cumulés : <b>90 % en 2014, 89 % en 2017</b>. C'est le chiffre à "
        "retenir : près de <b>9 ménages sur 10</b> dépendent d'une ressource ligneuse pour cuisiner, "
        "et cette part est stable. Toute politique de cuisson propre part donc de très loin.",
    )

# --- rangée 2 : cuisson propre + renouvelable=biomasse -------------------
c3, c4 = st.columns(2)
with c3:
    zmap = {"national": "National", "rural": "Villages", "urbain": "Villes"}
    cc = acces[acces.indicateur == "cuisson_propre"].assign(zone=lambda x: x.zone.map(zmap))
    fig = px.line(cc, x="annee", y="valeur", color="zone", markers=True,
                  color_discrete_map={"National": PALETTE["neutre"], "Villages": PALETTE["rural"], "Villes": PALETTE["urbain"]},
                  labels={"valeur": "% population", "annee": "", "zone": ""})
    apply_theme(fig, "Accès à une cuisson propre")
    show(fig)
    interpret(
        "Ce que montre le graphique",
        "l'accès à une cuisson propre (GPL, électricité, biogaz…) de 2000 à 2022. La courbe "
        "<b>villes</b> monte doucement vers <b>24 %</b> ; la courbe <b>villages</b> reste "
        "<b>collée à l'axe</b> : 0,3 % en 2000, <b>0,9 % en 2022</b>. En 22 ans, le rural a gagné "
        "0,6 point. C'est l'indicateur le plus figé de tout le tableau de bord.",
    )
with c4:
    fig = px.area(renou, x="annee", y="part_renouvelable_pct",
                  labels={"part_renouvelable_pct": "% de la conso finale d'énergie", "annee": ""})
    fig.update_traces(line_color=PALETTE["foret"], fillcolor="rgba(46,125,70,0.22)")
    apply_theme(fig, "Le « renouvelable » togolais est du bois de feu")
    show(fig)
    interpret(
        "Ce que montre le graphique",
        "la part des « renouvelables » dans la consommation finale d'énergie : autour de <b>75 %</b>. "
        "Un chiffre qui paraît flatteur, mais qui recouvre presque uniquement de la <b>biomasse "
        "traditionnelle</b> (bois, charbon), pas du solaire ou de l'éolien. Ici, un taux élevé de "
        "« renouvelable » est un <b>signe de pauvreté énergétique et de pression sur la forêt</b>, "
        "pas de transition réussie.",
    )

st.divider()

# --- rangée 3 : impact forêt + demande de bois --------------------------
c5, c6 = st.columns([3, 2])
with c5:
    fig = px.area(foret, x="annee", y="surface_km2",
                  labels={"surface_km2": "Surface forestière nationale (km²)", "annee": ""})
    fig.update_traces(line_color=PALETTE["foret"], fillcolor="rgba(46,125,70,0.15)")
    for an in (foret.annee.iloc[0], foret.annee.iloc[-1]):
        v = float(foret.loc[foret.annee == an, "surface_km2"].iloc[0])
        fig.add_annotation(x=an, y=v, text=f"{fnum(v)} km²", showarrow=True, arrowhead=2, ay=-22)
    apply_theme(fig, f"La forêt recule : −{fnum(foret.perte_cumulee_km2.iloc[-1])} km² depuis 1990")
    show(fig)
    interpret(
        "Ce que montre le graphique",
        "la surface forestière nationale, 1990-2021. Une pente <b>régulière, sans le moindre "
        "rebond</b> : −1 550 km² au total, soit <b>≈ 50 km²/an</b>. La couverture passe de "
        "<b>25 % à 22 %</b> du territoire. La constance de la baisse indique une pression "
        "structurelle (bois-énergie, agriculture, feux), pas un accident ponctuel.",
    )
with c6:
    pop_rurale = int(demo.loc[demo.annee == 2021, "population_rurale"].iloc[0])
    kg = st.slider("Consommation de bois (kg / personne / jour)", 0.5, 1.5, 1.0, 0.1,
                   help="Déplacez le curseur : l'estimation ci-dessous se met à jour.")
    mt = pop_rurale * kg * 365 / 1e9
    st.metric("Bois-énergie prélevé (estimation)", f"≈ {fnum(mt, 2)} Mt/an", f"{fnum(kg, 1)} kg/personne/jour")
    xs = [round(0.5 + 0.1 * i, 1) for i in range(11)]
    courbe = pd.DataFrame({"kg": xs, "mt": [pop_rurale * x * 365 / 1e9 for x in xs]})
    fig = px.line(courbe, x="kg", y="mt", markers=True,
                  labels={"mt": "Mt de bois / an", "kg": "kg / personne / jour"})
    fig.update_traces(line_color="#8C6239")
    fig.add_scatter(x=[kg], y=[mt], mode="markers", showlegend=False,
                    marker=dict(size=16, color="#5B3A1E"))
    fig.add_annotation(x=kg, y=mt, text=f"{fnum(mt, 2)} Mt", showarrow=True, arrowhead=2, ay=-28)
    apply_theme(fig, "Prélèvement selon l'hypothèse retenue")
    show(fig)
    interpret(
        "Comment lire ce curseur",
        f"on multiplie la population rurale 2021 (<b>{fnum(pop_rurale / 1e6, 1)} M</b>) par une "
        "consommation quotidienne de bois par personne : la <b>fourchette FAO</b> pour l'Afrique "
        f"subsaharienne va de 0,5 à 1,5 kg/j. Le point noir suit votre hypothèse : à "
        f"<b>{fnum(kg, 1)} kg/j</b>, le prélèvement est de <b>≈ {fnum(mt, 2)} Mt de bois par an</b>. "
        "Même l'hypothèse basse donne près d'un million de tonnes : l'ordre de grandeur, à lui seul, "
        "explique pourquoi la forêt ne peut pas suivre.",
    )

st.markdown("<div class='takeaway'>Les données ne permettent pas d'attribuer un % précis du recul forestier à la "
            "cuisson : mais <b>90 % de dépendance + recul ininterrompu + « renouvelable » = bois</b> établissent le lien.</div>",
            unsafe_allow_html=True)

vue = courbe.rename(columns={"kg": "kg_par_personne_jour", "mt": "bois_preleve_mt_par_an"}).round(3)
vue["hypothese_retenue"] = vue.kg_par_personne_jour == kg
export_view(vue, "menages_bois_energie_estimation.csv",
            caption=f"Prélèvement de bois-énergie selon l'hypothèse kg/j (curseur réglé sur {fnum(kg, 1)} kg/j).")

source("Banque Mondiale : SG.COK.* (cuisson), EG.CFT.ACCS.* , EG.FEC.RNEW.ZS, AG.LND.FRST.K2 (forêt), SP.RUR.TOTL · fourchette FAO Afrique subsaharienne")
