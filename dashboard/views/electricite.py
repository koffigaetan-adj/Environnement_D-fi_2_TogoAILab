"""Page 1 · Accès à l'électricité."""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

import pandas as pd  # noqa: E402
import plotly.express as px  # noqa: E402
import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from _shared import (set_accent, PALETTE, apply_theme, export_view, fnum,  # noqa: E402
                     interpret, load, show, source)

set_accent("electricite")

st.title(":material/bolt: Accès à l'électricité")
st.caption("Villes vs villages, fiabilité du réseau et distance à l'objectif d'accès universel 2030.")

acces = load("acces.csv")
demo = load("demographie.csv")
coupures = load("coupures.csv")

elec = acces[acces.indicateur == "electricite"].copy()
piv = elec.pivot(index="annee", columns="zone", values="valeur")
d = demo.set_index("annee")

sc, _ = st.columns([2, 3])
an = sc.select_slider("Année de référence", options=list(piv.index),
                      value=int(piv.index.max()), key="elec_annee")
prev = piv.loc[piv.index[0]]

k1, k2, k3, k4 = st.columns(4)
k1.metric(f"National ({an})", fnum(piv.loc[an, 'national'], unit="%"),
          f"{fnum(prev['national'])} % en {piv.index[0]}")
k2.metric("Villages", fnum(piv.loc[an, 'rural'], unit="%"), f"{fnum(prev['rural'])} % en {piv.index[0]}")
k3.metric("Villes", fnum(piv.loc[an, 'urbain'], unit="%"), f"{fnum(prev['urbain'])} % en {piv.index[0]}")
k4.metric("Écart villes / villages", f"{fnum(piv.loc[an, 'urbain'] - piv.loc[an, 'rural'])} pts",
          f"{fnum(prev['urbain'] - prev['rural'])} pts en {piv.index[0]}")

st.markdown("<div class='takeaway'>Les villes sont quasi entièrement électrifiées ; les villages restent "
            "<b>au quart</b>. L'écart s'est <b>creusé</b> : 38 pts en 1998 → 72 pts en 2022.</div>",
            unsafe_allow_html=True)

# --- rangée 1 : trajectoires + écart -----------------------------------------
c1, c2 = st.columns(2)
with c1:
    zmap = {"national": "National", "rural": "Villages", "urbain": "Villes"}
    e = elec.assign(zone=lambda x: x.zone.map(zmap))
    fig = px.line(e, x="annee", y="valeur", color="zone", markers=True,
                  color_discrete_map={"National": PALETTE["neutre"], "Villages": PALETTE["rural"], "Villes": PALETTE["urbain"]},
                  labels={"valeur": "% population", "annee": "", "zone": ""})
    apply_theme(fig, "Évolution de l'accès, 1998-2022")
    show(fig)
    interpret(
        "Ce que montre le graphique",
        "trois courbes très inégales. Les <b>villes</b> partent déjà à 41 % en 1998 et arrivent à "
        "<b>96 %</b> : elles sont, de fait, électrifiées. Les <b>villages</b> partent de 3 % et "
        "atteignent péniblement <b>25 %</b> en 24 ans. La courbe nationale (57 %) est une moyenne "
        "trompeuse : elle masque le fait que l'essentiel des gains a profité à l'urbain. Les deux "
        "trajectoires ne convergent pas : elles s'éloignent.",
    )
with c2:
    gap = (piv["urbain"] - piv["rural"]).reset_index(name="ecart")
    fig = px.area(gap, x="annee", y="ecart", labels={"ecart": "Écart villes − villages (points)", "annee": ""})
    fig.update_traces(line_color=PALETTE["climat_chaud"], fillcolor="rgba(214,69,69,0.18)")
    apply_theme(fig, "L'écart d'accès ne se referme pas")
    show(fig)
    interpret(
        "Ce que montre le graphique",
        "l'écart entre le taux urbain et le taux rural, en points de pourcentage. Il ne se réduit "
        "pas : il <b>grimpe de 38 points (1998) à 72 points (2022)</b>. Autrement dit, chaque année "
        "d'électrification a davantage bénéficié aux villes qu'aux villages. Tant que cette courbe "
        "monte, la fracture s'aggrave même quand le taux national progresse.",
    )

# --- rangée 2 : population sans accès + rythme ------------------------------
c3, c4 = st.columns(2)
with c3:
    df = piv.join(d[["population_totale", "population_rurale"]], how="inner")
    df["population_urbaine"] = df.population_totale - df.population_rurale
    df["Villages"] = df.population_rurale * (1 - df.rural / 100) / 1e6
    df["Villes"] = df.population_urbaine * (1 - df.urbain / 100) / 1e6
    long = df.reset_index().melt("annee", value_vars=["Villages", "Villes"], var_name="zone", value_name="p")
    fig = px.area(long, x="annee", y="p", color="zone",
                  color_discrete_map={"Villages": PALETTE["rural"], "Villes": PALETTE["urbain"]},
                  labels={"p": "Population sans électricité (millions)", "annee": "", "zone": ""})
    apply_theme(fig, "Qui n'a pas l'électricité ?")
    show(fig)
    der = df.iloc[-1]
    tot = der.Villages + der.Villes
    interpret(
        "Ce que montre le graphique",
        f"le nombre de personnes (et non le pourcentage) privées d'électricité, en croisant le taux "
        f"d'accès avec la population. En 2022, <b>{fnum(tot, 1)} millions de Togolais</b> n'ont pas "
        f"l'électricité, dont <b>{fnum(100 * der.Villages / tot)} % dans les villages</b>. La zone rurale "
        "(rouge) domine tout le graphique et ne se résorbe pas : la croissance démographique compense "
        "en partie les nouveaux raccordements.",
    )
with c4:
    span = piv.index[-1] - piv.index[0]
    ry = pd.DataFrame(
        [("Villages", (piv["rural"].iloc[-1] - piv["rural"].iloc[0]) / span),
         ("Villes", (piv["urbain"].iloc[-1] - piv["urbain"].iloc[0]) / span),
         ("National", (piv["national"].iloc[-1] - piv["national"].iloc[0]) / span)],
        columns=["zone", "pts"])
    fig = px.bar(ry, x="zone", y="pts", text_auto=".2f", color="zone",
                 color_discrete_map={"Villages": PALETTE["rural"], "Villes": PALETTE["urbain"], "National": PALETTE["neutre"]},
                 labels={"pts": "Points d'accès gagnés par an", "zone": ""})
    apply_theme(fig, "Rythme de progression (1998-2022)")
    fig.update_layout(showlegend=False)
    show(fig)
    interpret(
        "Ce que montre le graphique",
        "le nombre de points de pourcentage gagnés <i>par an</i>, en moyenne, sur la période. Les "
        "villes avancent à <b>+2,3 pts/an</b>, les villages à <b>+0,9 pt/an</b> : deux fois et demie "
        "plus lentement. En prolongeant ce rythme rural, l'accès universel dans les villages ne serait "
        "atteint que <b>vers 2100</b>. C'est l'argument central pour changer d'outil (solaire "
        "décentralisé) plutôt que d'accélérer marginalement le réseau.",
    )

st.divider()

# --- rangée 3 : fiabilité + trajectoire 2030 -------------------------------
c5, c6 = st.columns(2)
with c5:
    kpi = coupures.pivot(index="indicateur", columns="annee", values="valeur")
    paires = {"coupures_par_mois": "Coupures / mois", "entreprises_touchees_pct": "Entreprises touchées (%)",
              "ca_perdu_pct": "CA perdu (%)"}
    fig = go.Figure()
    for k, lab in paires.items():
        fig.add_scatter(x=[2009, 2016], y=[kpi.loc[k, 2009], kpi.loc[k, 2016]], mode="lines+markers+text",
                        name=lab, text=[fnum(kpi.loc[k, 2009]), fnum(kpi.loc[k, 2016])], textposition="top center")
    fig.update_xaxes(tickvals=[2009, 2016])
    apply_theme(fig, "Fiabilité du réseau : 2009 vs 2016")
    fig.update_layout(hovermode="closest")
    show(fig)
    interpret(
        "Ce que montre le graphique",
        "trois indicateurs d'enquête entreprises, entre 2009 et 2016. Signaux <b>contrastés</b> : les "
        "coupures se raréfient un peu (~7 → ~5 par mois) et coûtent moins cher en chiffre d'affaires "
        "(10,5 % → 3,7 %), mais la <b>part d'entreprises touchées grimpe de 80 % à 94 %</b>. "
        "Seulement deux points de mesure : on lit des ordres de grandeur, pas une tendance. "
        "Le message qui tient : avoir le réseau ne garantit pas un service fiable.",
    )
with c6:
    hist = piv["national"].reset_index()
    y0, x0 = hist["national"].iloc[-1], hist["annee"].iloc[-1]
    xs = list(range(int(x0), 2031))
    fig = go.Figure()
    fig.add_scatter(x=hist["annee"], y=hist["national"], mode="lines+markers", name="Observé",
                    line=dict(color=PALETTE["neutre"]))
    fig.add_scatter(x=xs, y=[y0 + (100 - y0) * (a - x0) / (2030 - x0) for a in xs], mode="lines",
                    name="Requis → 100 % en 2030", line=dict(color=PALETTE["energie"], dash="dash"))
    apply_theme(fig, "Distance à l'objectif 2030")
    show(fig)
    interpret(
        "Ce que montre le graphique",
        f"la courbe observée du taux national (jusqu'à 57 % en 2022) et la droite qu'il faudrait "
        f"suivre pour atteindre 100 % en 2030. La pente requise est de <b>+{fnum((100 - y0) / (2030 - x0), 1)} "
        f"points/an</b>, contre <b>+1,8 pt/an</b> réellement observé sur la dernière décennie : il "
        "faudrait <b>tripler le rythme</b>. Sans rupture de méthode, l'objectif d'accès universel "
        "en 2030 n'est pas atteignable. La page <i>Simulation 2030</i> permet de tester l'effort nécessaire.",
    )

vue = pd.DataFrame({
    "zone": ["national", "rural", "urbain"],
    f"acces_{piv.index[0]}_pct": [prev["national"], prev["rural"], prev["urbain"]],
    f"acces_{an}_pct": [piv.loc[an, "national"], piv.loc[an, "rural"], piv.loc[an, "urbain"]],
})
export_view(vue, "electricite_acces.csv",
            caption=f"Accès à l'électricité : {piv.index[0]} vs {an} (année de référence réglée ci-dessus).")

source("Banque Mondiale : EG.ELC.ACCS.* (accès), IC.ELC.* (fiabilité), SP.POP/RUR.TOTL (population) · objectif national d'accès universel")
