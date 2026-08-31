"""Page 5 · Forêts protégées : carte du Togo."""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

import plotly.express as px  # noqa: E402
import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from _shared import (PALETTE, REG_COLORS, apply_theme, export_view, fnum,  # noqa: E402
                     foret_points, geojson, interpret, load, set_accent, show, source, togo_map)
from src.viz import SEQ_FORET, VILLES_COORDS, VILLES_REGION  # noqa: E402

set_accent("forets")

st.title(":material/forest: Forêts classées & zones protégées")
st.caption("Situer les 53 aires protégées du Togo et repérer les zones naturelles les plus vulnérables.")

gj = geojson()
forets = load("forets.csv")
pts = foret_points()
foret_nat = load("foret_surface.csv")
clim = load("temp_climatologie.csv")

superf_tot = forets.superficie_km2.sum()
foret_nat_now = foret_nat.surface_km2.iloc[-1]
pct_protege = 100 * superf_tot / foret_nat_now
med_classement = int(forets.annee_creation.median())
sav = forets[forets.region == "Savanes"]
plus_grande = forets.loc[forets.superficie_km2.idxmax()]
perte_an = ((foret_nat.surface_km2.iloc[0] - foret_nat_now)
            / (foret_nat.annee.iloc[-1] - foret_nat.annee.iloc[0]))

k1, k2, k3, k4 = st.columns(4)
k1.metric("Aires protégées", f"{len(forets)} sites")
k2.metric("Superficie totale", f"{fnum(superf_tot)} km²",
          f"≈ {fnum(pct_protege, 1)} % de la forêt nationale")
k3.metric("Médiane de classement", f"{med_classement}", "réseau figé depuis l'indépendance")
k4.metric("Savanes (front sahélien)", f"{fnum(sav.superficie_km2.sum())} km²",
          f"{len(sav)} sites seulement")

st.markdown("<div class='takeaway'>L'effort de conservation est <b>concentré dans la bande centrale humide</b> et "
            "<b>quasi absent là où la pression climatique est la plus forte</b> : le Nord.</div>",
            unsafe_allow_html=True)

fc1, fc2 = st.columns(2)
regions = fc1.multiselect("Filtrer par région (carte de gauche)", sorted(forets.region.unique()),
                          default=sorted(forets.region.unique()), key="forets_regions")
cible_nom = fc2.selectbox("Localiser une forêt (carte de gauche)", ["-"] + sorted(forets.nom),
                          key="forets_recherche")
sel = forets[forets.region.isin(regions)]
if sel.empty:
    st.warning("Sélectionnez au moins une région pour afficher les cartes et les graphiques.")
    st.stop()
cible = pts[pts.nom == cible_nom] if cible_nom != "-" else pts.iloc[0:0]

# --- rangée 1 : deux cartes du Togo ------------------------------------
m1, m2 = st.columns(2)
with m1:
    fig = togo_map(sel, gj, color="superficie_km2",
                   title="Les 53 forêts classées du Togo",
                   color_continuous_scale=SEQ_FORET, range_color=(0, 45), hover_name="nom",
                   hover_data={"id": False, "region": True, "prefecture": True,
                               "annee_creation": ":.0f", "superficie_km2": ":.1f"},
                   labels={"superficie_km2": "km²"})
    pts_sel = pts[pts.id.isin(sel.id)]
    fig.add_trace(go.Scattergeo(
        lat=pts_sel.lat, lon=pts_sel.lon, mode="markers", text=pts_sel.nom,
        customdata=pts_sel.superficie_km2,
        marker=dict(size=(pts_sel.superficie_km2 ** 0.5) * 2.2 + 4, color="#1B5E20",
                    opacity=0.55, line=dict(width=0.5, color="white")),
        name="Forêts", hovertemplate="%{text}<br>%{customdata:.1f} km²<extra></extra>", showlegend=False,
    ))
    if not cible.empty:
        fig.add_trace(go.Scattergeo(
            lat=cible.lat, lon=cible.lon, mode="markers+text", text=cible.nom,
            textposition="top center", textfont=dict(size=11, color="#B00020"),
            marker=dict(size=22, color="rgba(0,0,0,0)", line=dict(width=3, color="#B00020")),
            hoverinfo="skip", showlegend=False,
        ))
    show(fig)
    interpret(
        "Comment lire cette carte",
        "les 53 forêts classées, cadrées sur le seul territoire togolais (contour national embarqué). "
        "Chaque point est d'autant plus <b>gros</b> et <b>vert foncé</b> que la forêt est étendue. On "
        "voit tout de suite que les grands sites sont concentrés dans la <b>bande centrale</b> "
        "(Plateaux, Centrale, Kara) et que le <b>Nord et le littoral sont clairsemés</b>. Filtrez par "
        f"région ci-dessus pour isoler un territoire. La plus grande : <b>{plus_grande['nom']}</b> "
        f"({plus_grande['region']}, {fnum(plus_grande['superficie_km2'])} km²).",
    )
with m2:
    fig = togo_map(sel, gj, color="region", title="Aires par région + gradient de température",
                   color_discrete_map=REG_COLORS, hover_name="nom",
                   hover_data={"id": False, "superficie_km2": ":.1f"}, labels={"region": "Région"})
    v = clim[clim.mesure == "max"].groupby("ville", as_index=False).valeur_moy.mean()
    v["lat"] = v.ville.map(lambda x: VILLES_COORDS[x][0])
    v["lon"] = v.ville.map(lambda x: VILLES_COORDS[x][1])
    fig.add_trace(go.Scattergeo(
        lat=v.lat, lon=v.lon, mode="markers+text", text=v.ville, textposition="top right",
        textfont=dict(size=9, color="#333"),
        marker=dict(size=11, color=v.valeur_moy, colorscale="YlOrRd", cmin=29, cmax=36,
                    line=dict(width=1, color="white"), showscale=True,
                    colorbar=dict(title="T°max (°C)", x=1.0, y=0.55, yanchor="middle",
                                  len=0.55, thickness=12)),
        name="Villes", showlegend=False,
        hovertemplate="%{text}<br>%{marker.color:.1f} °C<extra></extra>",
    ))
    show(fig)
    interpret(
        "Comment lire cette carte",
        "les mêmes polygones, colorés par <b>région</b>, avec en surimpression les <b>10 villes "
        "météo</b> (rond d'autant plus rouge qu'il y fait chaud). La lecture croisée est parlante : "
        "les ronds les plus chauds (Savanes, Kara) sont dans les zones où les polygones verts sont "
        "les plus rares. <b>Là où la pression climatique est la plus forte, la protection est la "
        "plus faible.</b>",
    )

st.divider()

# --- rangée 2 : par région + année de classement --------------------
c1, c2 = st.columns(2)
with c1:
    agg = (forets.groupby("region")
           .agg(nb_sites=("nom", "size"), superficie_km2=("superficie_km2", "sum"))
           .round(1).reset_index().sort_values("superficie_km2", ascending=False))
    fig = px.bar(agg, x="region", y="superficie_km2", text="nb_sites", color="region",
                 color_discrete_map=REG_COLORS, labels={"superficie_km2": "Superficie protégée (km²)", "region": ""})
    fig.update_traces(texttemplate="%{text} sites", textposition="outside")
    apply_theme(fig, "Un réseau très inégal selon les régions")
    fig.update_layout(showlegend=False)
    show(fig)
    t3 = agg.head(3).reset_index(drop=True)
    mar = agg[agg.region == "Maritime"].iloc[0]
    sv = agg[agg.region == "Savanes"].iloc[0]
    interpret(
        "Ce que montre le graphique",
        "la superficie totale classée par région (barres) et le nombre de sites (étiquettes). "
        f"L'effort se concentre sur <b>{t3.loc[0, 'region']} ({fnum(t3.loc[0, 'superficie_km2'])} km²), "
        f"{t3.loc[1, 'region']} ({fnum(t3.loc[1, 'superficie_km2'])}), {t3.loc[2, 'region']} "
        f"({fnum(t3.loc[2, 'superficie_km2'])})</b>. Les <b>Savanes</b>, front sahélien, n'ont que "
        f"<b>{int(sv.nb_sites)} sites / {fnum(sv.superficie_km2)} km²</b>. La <b>Maritime</b> affiche "
        f"{int(mar.nb_sites)} sites… pour <b>{fnum(mar.superficie_km2)} km² au total</b> : des reliquats "
        "péri-urbains grignotés par l'étalement urbain. Nombre de sites et surface protégée ne disent "
        "pas la même chose.",
    )
with c2:
    cre = forets.dropna(subset=["annee_creation"]).copy()
    cre["decennie"] = (cre.annee_creation // 10 * 10).astype(int)
    h = cre.groupby("decennie", as_index=False).size().rename(columns={"size": "nb"})
    h["periode"] = h.decennie.map(lambda dd: "Avant 1960" if dd < 1960 else "Après 1960")
    fig = px.bar(h, x="decennie", y="nb", color="periode",
                 color_discrete_map={"Avant 1960": PALETTE["neutre"], "Après 1960": PALETTE["foret"]},
                 labels={"decennie": "Décennie de classement", "nb": "Nombre de sites", "periode": ""})
    apply_theme(fig, "Un patrimoine hérité de la période coloniale")
    show(fig)
    interpret(
        "Ce que montre le graphique",
        f"le nombre d'aires classées par décennie, sur les {len(cre)} sites dont on connaît la date. "
        f"L'écrasante majorité date d'<b>avant 1960</b> (médiane : <b>{med_classement}</b>), c'est-à-dire "
        "de la période coloniale ; les barres <b>après l'indépendance</b> sont minces. Le réseau protégé "
        "n'a donc <b>quasiment pas été étendu depuis 60 ans</b>, alors que la pression, elle, a "
        f"beaucoup augmenté. ({len(forets) - len(cre)}/{len(forets)} sites n'ont pas de date exploitable.)",
    )

st.divider()

# --- rangée 3 : contexte national + vulnérabilité -------------------
c3, c4 = st.columns(2)
with c3:
    fig = px.area(foret_nat, x="annee", y="surface_km2",
                  labels={"surface_km2": "Forêt nationale (km²)", "annee": ""})
    fig.update_traces(line_color=PALETTE["foret"], fillcolor="rgba(46,125,70,0.15)")
    fig.add_hline(y=superf_tot, line_dash="dot", line_color=PALETTE["emission"],
                  annotation_text=f"Total des {len(forets)} aires : {fnum(superf_tot)} km²")
    apply_theme(fig, "La forêt nationale recule sous le réseau protégé")
    show(fig)
    interpret(
        "Ce que montre le graphique",
        f"la forêt nationale totale (aire verte) avec, en pointillé, la <b>somme des {len(forets)} aires "
        f"classées ({fnum(superf_tot)} km²)</b>. Deux enseignements : le réseau protégé ne représente que "
        f"<b>≈ {fnum(pct_protege, 1)} %</b> de la forêt du pays, et la <b>perte nette annuelle "
        f"(≈ {fnum(perte_an)} km²) équivaut à {fnum(100 * perte_an / superf_tot)} % de tout ce réseau, "
        f"chaque année</b>. Protéger {fnum(pct_protege, 1)} % pendant qu'on perd l'équivalent ailleurs "
        "ne suffit pas : d'où l'axe « protéger <i>et étendre</i> ».",
    )
with c4:
    reg_t = (clim[clim.mesure == "max"].assign(region=lambda x: x.ville.map(VILLES_REGION))
             .groupby("region", as_index=False).valeur_moy.mean().rename(columns={"valeur_moy": "tmax"}))
    syn = agg.merge(reg_t, on="region", how="left")
    fig = px.scatter(syn, x="tmax", y="superficie_km2", size="nb_sites", color="region", text="region",
                     color_discrete_map=REG_COLORS, size_max=45,
                     labels={"tmax": "T° max moyenne régionale (°C)", "superficie_km2": "Superficie protégée (km²)"})
    fig.update_traces(textposition="top center")
    apply_theme(fig, "Chaleur régionale vs effort de protection")
    fig.update_layout(showlegend=False)
    show(fig)
    interpret(
        "Comment lire ce nuage",
        "en abscisse la chaleur moyenne de la région, en ordonnée la superficie protégée, et la "
        "<b>taille des bulles</b> = le nombre de sites. La région idéale serait <b>en haut à "
        "droite</b> (chaude et bien protégée). Or les <b>Savanes</b> sont <b>en bas à droite</b> : "
        "les plus chaudes, presque pas protégées. C'est la synthèse de la page : <b>la zone la plus "
        "vulnérable est aussi la moins couverte</b>, elle doit être la priorité de reboisement.",
    )

vue = sel.drop(columns=[c for c in ("geometry", "wkt") if c in sel.columns])
export_view(vue, "forets_selection.csv",
            caption=f"Les {len(sel)} forêts classées des régions sélectionnées : {', '.join(regions)}.")

source("Cadastre des forêts classées (MERF) · superficies recalculées (UTM 31N) · Banque Mondiale AG.LND.FRST.K2 · relevés météo 10 villes")
