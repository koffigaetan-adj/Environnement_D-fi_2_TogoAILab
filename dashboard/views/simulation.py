"""Page · Simulation : Vision 2030.

Projection illustrative : on part des tendances observées et on ajoute un
« effort » réglable pour visualiser la cible atteinte en 2030.
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

import pandas as pd  # noqa: E402
import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from _shared import (set_accent, PALETTE, apply_theme, export_view, fnum,  # noqa: E402
                     interpret, load, show, source)

set_accent("simulation")

st.title(":material/trending_up: Simulation : Vision 2030")
st.caption("Modèle illustratif : tendance observée + effort réglable → cible 2030. "
           "Hypothèses simples et affichées ; ce n'est pas une prévision.")

acces = load("acces.csv")
foret_nat = load("foret_surface.csv")
demo = load("demographie.csv")

er = acces[(acces.indicateur == "electricite") & (acces.zone == "rural")].sort_values("annee")
cr = acces[(acces.indicateur == "cuisson_propre") & (acces.zone == "rural")].sort_values("annee")

# --- points de départ & tendances observées (calculés depuis data/processed/) ---
Y1 = 2030


def _pente(df, col):
    """Pente linéaire simple (première → dernière observation), en unité/an."""
    d = df.dropna(subset=[col]).sort_values("annee")
    return (d[col].iloc[-1] - d[col].iloc[0]) / (d.annee.iloc[-1] - d.annee.iloc[0])


Y0 = int(er.annee.max())                       # dernière année d'accès (2022)
YF0 = int(foret_nat.annee.max())              # dernière année de surface forestière (2021)
ELEC0, ELEC_TREND = er.valeur.iloc[-1], _pente(er, "valeur")
CUIS0, CUIS_TREND = cr.valeur.iloc[-1], _pente(cr, "valeur")
FOR0 = foret_nat.surface_km2.iloc[-1]
FOR_LOSS = -_pente(foret_nat, "surface_km2")   # perte nette annuelle (km²/an, > 0)

_pr = demo[["annee", "population_rurale"]].dropna().sort_values("annee").tail(11)
POP_RUR_2030 = (_pr.population_rurale.iloc[-1]
                + _pente(_pr, "population_rurale") * (Y1 - _pr.annee.iloc[-1]))

ELEC_LVL = {"Tendance": 0.0, "Modéré": 2.0, "Soutenu": 3.5, "Volontariste": 5.5}
CUIS_LVL = {"Tendance": 0.0, "Modéré": 0.8, "Soutenu": 1.5, "Volontariste": 2.5}
FOR_LVL = {"Aucun": 0, "Partiel": 40, "Fort": 70, "Total": 100}


def niveau(col, titre, sous, options, defaut, key):
    col.markdown(f"<div style='font-weight:700;color:var(--accent)'>{titre}</div>"
                 f"<div style='font-size:.8rem;color:#6B7C7A;margin-bottom:6px'>{sous}</div>",
                 unsafe_allow_html=True)
    choix = col.segmented_control(titre, list(options), default=defaut,
                                  key=key, label_visibility="collapsed")
    return options[choix or defaut]


with st.container(border=True):
    st.markdown("##### :material/tune: Réglez l'effort d'ici 2030")
    c1, c2, c3 = st.columns(3)
    eff_elec = niveau(c1, "Électrification rurale", "points d'accès / an, en plus de la tendance",
                      ELEC_LVL, "Soutenu", "eff_elec")
    eff_cuis = niveau(c2, "Cuisson propre rurale", "points / an, en plus de la tendance",
                      CUIS_LVL, "Soutenu", "eff_cuis")
    eff_for = niveau(c3, "Recul forestier évité", "part de la perte annuelle stoppée",
                     FOR_LVL, "Fort", "eff_for")
    st.caption(f"Effort retenu : électricité **+{fnum(eff_elec, 1)} pt/an** · "
               f"cuisson **+{fnum(eff_cuis, 2)} pt/an** · forêt **{fnum(eff_for)} % de perte évitée**.")


def project(v0, y0, slope, y1=Y1):
    yrs = list(range(y0, y1 + 1))
    return yrs, [min(100.0, v0 + slope * (y - y0)) for y in yrs]


# --- projections ---------------------------------------------------------
ye, elec_base = project(ELEC0, Y0, ELEC_TREND)
_, elec_scen = project(ELEC0, Y0, ELEC_TREND + eff_elec)
yc, cuis_base = project(CUIS0, Y0, CUIS_TREND)
_, cuis_scen = project(CUIS0, Y0, CUIS_TREND + eff_cuis)
yf = list(range(YF0, Y1 + 1))
for_base = [FOR0 - FOR_LOSS * (y - YF0) for y in yf]
for_scen = [FOR0 - FOR_LOSS * (1 - eff_for / 100) * (y - YF0) for y in yf]

elec_2030, elec_2030_base = elec_scen[-1], elec_base[-1]
cuis_2030, cuis_2030_base = cuis_scen[-1], cuis_base[-1]
for_2030, for_2030_base = for_scen[-1], for_base[-1]
sans_elec_2030 = POP_RUR_2030 * (1 - elec_2030 / 100)
sans_elec_2030_base = POP_RUR_2030 * (1 - elec_2030_base / 100)

# CO2 préservé dans le stock forestier grâce au recul évité (ordre de grandeur)
CARBONE_THA = 60          # tonnes de carbone par hectare (forêt tropicale sèche)
km2_preserves = for_2030 - for_2030_base
co2_preserve_mt = km2_preserves * 100 * CARBONE_THA * 44 / 12 / 1e6   # Mt CO2

OBJ_ELEC, OBJ_CUIS = 60, 15          # cibles 2030 (% d'accès rural)
OBJ_SANS_ELEC_M = 2.0                # cible « moins de 2 M » de ruraux non raccordés

st.subheader("Vision 2030 : résultat")
k1, k2, k3, k4 = st.columns(4)
k1.metric("Accès électricité rural", fnum(elec_2030, unit="%"),
          f"+{fnum(elec_2030 - elec_2030_base)} pts vs fil de l'eau ({fnum(elec_2030_base, unit='%')})")
k2.metric("Cuisson propre rurale", fnum(cuis_2030, unit="%"),
          f"+{fnum(cuis_2030 - cuis_2030_base)} pts vs fil de l'eau ({fnum(cuis_2030_base, unit='%')})")
k3.metric("Ruraux sans électricité", fnum(sans_elec_2030 / 1e6, 1, "M"),
          f"−{fnum((sans_elec_2030_base - sans_elec_2030) / 1e6, 1)} M vs fil de l'eau")
k4.metric("Forêt nationale", f"{fnum(for_2030)} km²",
          f"+{fnum(for_2030 - for_2030_base)} km² vs fil de l'eau")

# --- écart restant à la cible, en toutes lettres, sous chaque jauge --------
elec_gap, cuis_gap = OBJ_ELEC - elec_2030, OBJ_CUIS - cuis_2030
sans_gap = sans_elec_2030 / 1e6 - OBJ_SANS_ELEC_M
for_residuel = FOR_LOSS * (1 - eff_for / 100)
k1.caption(f"Cible {fnum(OBJ_ELEC)} % atteinte, avec {fnum(-elec_gap, 1)} point de marge."
           if elec_gap <= 0 else
           f"Il manque encore {fnum(elec_gap, 1)} point pour atteindre la cible de {fnum(OBJ_ELEC)} %.")
k2.caption(f"Cible {fnum(OBJ_CUIS)} % atteinte, avec {fnum(-cuis_gap, 1)} point de marge."
           if cuis_gap <= 0 else
           f"Il manque encore {fnum(cuis_gap, 1)} point pour atteindre la cible de {fnum(OBJ_CUIS)} %.")
k3.caption(f"Cible « moins de {fnum(OBJ_SANS_ELEC_M, 1)} M » atteinte."
           if sans_gap <= 0 else
           f"Encore {fnum(sans_gap, 1)} M au-dessus de la cible « moins de {fnum(OBJ_SANS_ELEC_M, 1)} M ».")
k4.caption("Cible « perte nette nulle » atteinte : la courbe devient horizontale."
           if eff_for >= 100 else
           f"Il se perd encore {fnum(for_residuel)} km² de forêt par an ; cible « perte nette nulle » non atteinte.")

st.markdown(
    f"<div class='takeaway'><b>Co-bénéfice climat :</b> les <b>{fnum(km2_preserves)} km²</b> de forêt "
    f"préservés d'ici 2030 représentent de l'ordre de <b>{fnum(co2_preserve_mt)} Mt de CO₂</b> maintenues "
    f"dans le stock forestier (hyp. {CARBONE_THA} tC/ha, forêt tropicale sèche) · à comparer aux "
    f"~0,24 Mt/an émises par la production d'électricité.</div>",
    unsafe_allow_html=True,
)

st.divider()


def trio(observed_x, observed_y, base_x, base_y, scen_x, scen_y, ytitle, title, color):
    fig = go.Figure()
    fig.add_scatter(x=observed_x, y=observed_y, mode="lines+markers", name="Observé",
                    line=dict(color=PALETTE["neutre"]))
    fig.add_scatter(x=base_x, y=base_y, mode="lines", name="Au fil de l'eau",
                    line=dict(color=PALETTE["neutre"], dash="dot"))
    fig.add_scatter(x=scen_x, y=scen_y, mode="lines", name="Avec effort",
                    line=dict(color=color, width=3))
    apply_theme(fig, title)
    return fig


g1, g2 = st.columns(2)
with g1:
    fig = trio(er.annee, er.valeur, ye, elec_base, ye, elec_scen,
               "% des villages", "Accès à l'électricité : milieu rural", PALETTE["energie"])
    fig.add_hline(y=OBJ_ELEC, line_dash="dash", line_color=PALETTE["foret"],
                  annotation_text=f"cible {fnum(OBJ_ELEC)} %")
    show(fig)
    interpret(
        "Ce que montre la courbe",
        f"au rythme actuel (~{fnum(ELEC_TREND, 1)} pt/an), les villages plafonneraient à "
        f"<b>{fnum(elec_2030_base)} % en 2030</b> : l'objectif d'accès universel resterait hors de portée. "
        f"Avec <b>+{fnum(eff_elec, 1)} pt/an</b> d'effort supplémentaire (déploiement de kits solaires et de "
        f"mini-réseaux), la trajectoire « avec effort » atteint <b>{fnum(elec_2030)} %</b>, soit "
        f"<b>{fnum((sans_elec_2030_base - sans_elec_2030) / 1e6, 1)} million de personnes</b> raccordées en plus "
        "par rapport au fil de l'eau. L'écart entre les deux traits pointillé/plein est exactement l'enjeu "
        "de la décennie.",
    )
with g2:
    fig = trio(cr.annee, cr.valeur, yc, cuis_base, yc, cuis_scen,
               "% des villages", "Accès à une cuisson propre : milieu rural", "#8C6239")
    fig.add_hline(y=OBJ_CUIS, line_dash="dash", line_color=PALETTE["foret"],
                  annotation_text=f"cible {fnum(OBJ_CUIS)} %")
    show(fig)
    interpret(
        "Ce que montre la courbe",
        f"la tendance observée est quasi plate : sans rupture, la cuisson propre rurale serait encore "
        f"à <b>{fnum(cuis_2030_base)} % en 2030</b> : autrement dit, rien n'aurait changé depuis 2000. "
        f"L'effort simulé (<b>+{fnum(eff_cuis, 2)} pt/an</b> : subvention du GPL, bouteilles consignées, "
        f"foyers améliorés) porte la cible à <b>{fnum(cuis_2030)} %</b>. C'est l'indicateur le plus difficile "
        "à bouger : il part de presque zéro et demande une politique dédiée, découplée de l'électrification.",
    )

fig = trio(foret_nat[foret_nat.annee >= 1990].annee, foret_nat[foret_nat.annee >= 1990].surface_km2,
           yf, for_base, yf, for_scen, "km²", "Surface forestière nationale", PALETTE["foret"])
show(fig)
interpret(
    "Ce que montre la courbe",
    f"prolongée telle quelle, la perte de ~{fnum(FOR_LOSS)} km²/an amène la forêt à "
    f"<b>{fnum(for_2030_base)} km² en 2030</b>. En évitant <b>{fnum(eff_for)} %</b> de cette perte "
    "(surveillance des aires classées, filière bois-énergie durable, reboisement : cf. page "
    "<i>Recommandations</i>), la courbe « avec effort » se stabilise à "
    f"<b>{fnum(for_2030)} km²</b>, soit <b>{fnum(for_2030 - for_2030_base)} km² de forêt préservés</b>. "
    "À 100 %, la perte nette est stoppée et la courbe devient horizontale ; il faudrait un volet "
    "reboisement plus ambitieux pour la faire remonter.",
)

st.divider()
st.markdown(
    f"""
    ##### Hypothèses du modèle
    - Points de départ : accès rural **{fnum(ELEC0, 1)} %** ({Y0}), cuisson propre rurale
      **{fnum(CUIS0, 1)} %** ({Y0}), forêt **{fnum(FOR0)} km²** ({YF0}).
    - Tendances « au fil de l'eau » = pentes linéaires observées (~{fnum(ELEC_TREND, 1)} pt/an pour
      l'électricité, ~{fnum(CUIS_TREND, 2)} pt/an pour la cuisson, −{fnum(FOR_LOSS)} km²/an pour la forêt).
    - Population rurale {Y1} ≈ **{fnum(POP_RUR_2030 / 1e6, 2)} M** (extrapolation linéaire).
    - L'« effort » est supposé **constant** sur {Y0}-{Y1} et **s'ajoute** à la tendance. Aucun effet de
      saturation ni de rebond n'est modélisé au-delà du plafond à 100 %.
    """
)
proj = (pd.DataFrame({"annee": ye, "elec_rural_fil_eau_pct": elec_base, "elec_rural_avec_effort_pct": elec_scen,
                      "cuisson_rurale_fil_eau_pct": cuis_base, "cuisson_rurale_avec_effort_pct": cuis_scen})
        .merge(pd.DataFrame({"annee": yf, "foret_fil_eau_km2": for_base, "foret_avec_effort_km2": for_scen}),
               on="annee", how="outer").sort_values("annee").round(2))
export_view(proj, "simulation_2030_trajectoires.csv",
            caption=f"Trajectoires projetées selon l'effort réglé : électricité +{fnum(eff_elec, 1)} pt/an, "
                    f"cuisson +{fnum(eff_cuis, 2)} pt/an, {fnum(eff_for)} % de perte forestière évitée.")

source("Projection propre à partir de `data/processed/` (acces, foret_surface, demographie) · Banque Mondiale")
