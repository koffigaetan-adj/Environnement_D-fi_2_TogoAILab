"""Page · Recommandations stratégiques."""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from _shared import set_accent, PALETTE, apply_theme, interpret, load, show, source  # noqa: E402

set_accent("recommandations")

st.title(":material/flag: Recommandations stratégiques")
st.caption("Cinq axes issus du diagnostic : ciblés sur le dénominateur commun : le Nord rural. "
           "Chaque axe : constat chiffré → mécanisme → mesures → acteurs → cible.")

acces = load("acces.csv")
el = acces[acces.indicateur == "electricite"].pivot(index="annee", columns="zone", values="valeur")
cp = acces[acces.indicateur == "cuisson_propre"].pivot(index="annee", columns="zone", values="valeur")

st.markdown(
    "<div class='takeaway'>Le diagnostic converge : <b>électricité, cuisson, chaleur et déforestation "
    "désignent le même territoire</b> : les villages, surtout au Nord. Concentrer les moyens sur cette "
    "cible, c'est agir sur les quatre problèmes en même temps, avec des co-bénéfices santé et climat.</div>",
    unsafe_allow_html=True,
)

# --- La fracture rurale, visuel d'ouverture -----------------------------
st.subheader("Le point de départ : une fracture rurale sur les deux fronts")
pairs = [("Électricité", el.loc[2022, "rural"], el.loc[2022, "urbain"]),
         ("Cuisson propre", cp.loc[2022, "rural"], cp.loc[2022, "urbain"])]
fig = go.Figure()
for i, (label, r, u) in enumerate(pairs):
    fig.add_scatter(x=[r, u], y=[label, label], mode="lines", line=dict(color="#D0D5DD", width=7),
                    showlegend=False, hoverinfo="skip")
    fig.add_scatter(x=[r], y=[label], mode="markers+text", marker=dict(size=20, color=PALETTE["rural"]),
                    text=[f"{r:.1f} %"], textposition="bottom center", name="Villages", showlegend=(i == 0))
    fig.add_scatter(x=[u], y=[label], mode="markers+text", marker=dict(size=20, color=PALETTE["urbain"]),
                    text=[f"{u:.0f} %"], textposition="top center", name="Villes", showlegend=(i == 0))
fig.update_xaxes(range=[-6, 106], ticksuffix=" %", title="% de la population : 2022")
apply_theme(fig, "")
show(fig)
interpret(
    "Lecture",
    "sur les deux indicateurs, le point rouge (villages) reste bloqué à gauche. L'écart ville / village "
    "atteint <b>~72 points</b> pour l'électricité et <b>~23 points</b> pour la cuisson propre. Les villes "
    "sont un problème de <i>densification</i> (raccorder les derniers 4 %) ; les villages, un problème "
    "d'<i>accès tout court</i>. Les cinq axes ci-dessous portent donc presque exclusivement sur le rural.",
)

st.divider()


def axe(num, titre, icone, constat, mecanisme, mesures, acteurs, cible):
    st.subheader(f":material/{icone}: Axe {num} · {titre}")
    interpret("Constat", constat)
    puces = "".join(f"<li>{m}</li>" for m in mesures)
    st.markdown(
        f"<p><b>Pourquoi ça marche.</b> {mecanisme}</p>"
        f"<p><b>Mesures concrètes</b></p><ul>{puces}</ul>"
        f"<p><b>Acteurs / leviers.</b> {acteurs}</p>"
        f"<div class='takeaway'><b>Cible 2030 :</b> {cible}</div>",
        unsafe_allow_html=True,
    )
    st.write("")


axe(1, "Électrifier le rural par le décentralisé", "bolt",
    "3,7 M de ruraux sans électricité, dispersés sur tout le territoire. Le réseau progresse de "
    "<b>~0,9 point/an</b> en milieu rural : à ce rythme, l'accès universel villageois n'arriverait "
    "que vers 2100. L'extension de lignes est trop lente et trop chère pour un habitat dispersé.",
    "le solaire décentralisé s'installe en semaines, pas en années, et son coût ne dépend pas de la "
    "distance au réseau. Il capte exactement la population que l'extension de lignes laisse de côté.",
    ["Kits solaires domestiques en <b>paiement échelonné</b> (pay-as-you-go) pour l'éclairage, la "
     "recharge et la radio/TV : modèle déjà éprouvé au Togo (CIZO).",
     "<b>Mini-réseaux solaires villageois</b> (10-100 kW) pour les bourgs : usages productifs "
     "(mouture, froid, ateliers), écoles et centres de santé.",
     "Réserver l'extension du <b>réseau national</b> à la densification urbaine et péri-urbaine, "
     "où le coût par raccordement est faible.",
     "Guichet unique de financement + garanties pour les opérateurs privés ruraux."],
    "AT2ER (agence d'électrification rurale et énergies renouvelables), opérateurs off-grid privés, "
    "bailleurs (Banque mondiale, BAD, UE), CEET pour l'urbain.",
    "accès rural <b>25 % → 60 %</b> et nombre de ruraux non raccordés ramené <b>sous 2 M</b>.")

axe(2, "Sortir le rural du bois de cuisson", "local_fire_department",
    "<b>89 % des ménages</b> cuisinent au bois ou au charbon de bois (2017). La cuisson propre rurale "
    "est à <b>0,9 %</b> et n'a pas bougé depuis 2000. Le rural a un meilleur accès à l'électricité "
    "(25 %) qu'à une cuisson propre : la transition n'a jamais démarré hors des villes.",
    "remplacer le foyer trois-pierres réduit d'un coup la consommation de bois (foyers améliorés : "
    "−30 à −50 %) et la fumée intérieure ; le GPL supprime le prélèvement forestier. Les deux gaz "
    "les plus problématiques du secteur énergie (CH₄, N₂O) viennent de cette combustion inefficace.",
    ["<b>Filière GPL rurale</b> : petites bouteilles consignées, points de vente de proximité, "
     "subvention ciblée sur la première bouteille + le brûleur.",
     "Déploiement massif de <b>foyers améliorés</b> certifiés, via artisans locaux formés.",
     "<b>Filière bois-énergie durable</b> (plantations dédiées, agroforesterie) pour la demande "
     "résiduelle qui restera au bois.",
     "Campagnes santé : la fumée de cuisine est une cause majeure de maladies respiratoires."],
    "Ministère de l'énergie, MERF, distributeurs GPL, ONG, coopératives d'artisans, collectivités.",
    "cuisson propre rurale <b>0,9 % → 15 %</b> ; part des ménages au bois/charbon <b>89 % → &lt; 70 %</b>.")

axe(3, "Protéger et étendre la forêt", "forest",
    "La forêt nationale recule de <b>~50 km²/an</b> depuis 1990 (25 % → 22 % du territoire). Les "
    "53 aires classées ne couvrent que <b>915 km² (7,5 %)</b> de la forêt, le réseau n'a pas été "
    "étendu depuis ~1955, et les Savanes : front sahélien : n'ont que 4 sites / 92 km².",
    "la protection passive ne suffit pas quand la pression (bois-énergie, agriculture, feux) est "
    "forte. Il faut à la fois <i>défendre</i> l'existant et <i>reconstituer</i> du couvert là où il "
    "a disparu, en priorité au Nord et en périphérie des villes.",
    ["<b>Reclasser et étendre</b> le réseau d'aires protégées ; priorité à une <b>ceinture verte</b> "
     "dans les Savanes contre l'avancée du Sahel.",
     "<b>Restaurer</b> les reliquats péri-urbains de la région Maritime (10 sites, 1 km² au total).",
     "Surveillance par <b>télédétection</b> + brigades forestières ; sanctions effectives.",
     "Coupler le reboisement aux axes 1 et 2 : moins on dépend du bois-énergie, moins la pression "
     "sur ces forêts est forte."],
    "MERF, collectivités, communautés locales (gestion participative), programmes de reboisement "
    "national, financements carbone.",
    "<b>perte nette forestière nulle</b> à l'horizon 2030, puis reconquête vers 25 % de couverture ; "
    "superficie classée dans les Savanes <b>en hausse</b>.")

axe(4, "Verrouiller un mix électrique propre", "solar_power",
    "Les émissions de CO₂ de la production d'électricité restent faibles (~0,24 Mt/an) mais "
    "<b>en hausse</b> avec le recours aux centrales thermiques. Or c'est <b>au Nord</b>, le plus "
    "chaud et le plus ensoleillé, que la demande de froid va croître : et que la ressource solaire "
    "est la meilleure.",
    "les choix d'infrastructure d'aujourd'hui engagent 20-30 ans. Bâtir maintenant un socle solaire "
    "évite un <i>lock-in fossile</i> coûteux à défaire ensuite, et fait coïncider l'offre (soleil "
    "du Nord) avec le besoin (rafraîchissement, chaîne du froid).",
    ["Prioriser le <b>solaire utility-scale</b> (dans la lignée de la centrale de Blitta) et le "
     "solaire décentralisé plutôt que de nouvelles capacités thermiques.",
     "Stockage et gestion de pointe pour la demande de climatisation/froid en saison sèche.",
     "Normes de <b>bâti bioclimatique</b> (inertie, ventilation naturelle) pour réduire le besoin "
     "de froid à la source.",
     "Anticiper la <b>chaîne du froid</b> médicale et alimentaire dans les zones nouvellement "
     "électrifiées."],
    "Ministère de l'énergie, CEET, producteurs indépendants (IPP), régulateur, bailleurs climat.",
    "<b>part du solaire en forte hausse</b> dans le mix ; pas de nouvelle centrale thermique de base.")

axe(5, "Fiabiliser les données et le pilotage", "insights",
    "Plusieurs angles morts limitent le diagnostic : fiabilité du réseau connue sur <b>2 points</b> "
    "d'enquête (2009, 2016), climat sur <b>7 ans</b>, inventaire GES d'<b>une seule année</b> (2018) "
    "et exprimé en masses de gaz, <b>16/53</b> forêts sans date de classement.",
    "on ne pilote bien que ce qu'on mesure. Des séries à jour et comparables permettent de vérifier "
    "si les axes 1 à 4 produisent leurs effets, et d'arbitrer les budgets.",
    ["Publier l'inventaire GES <b>en CO₂-équivalent</b> (et non en masse brute), mis à jour "
     "régulièrement.",
     "<b>Cadastre forestier</b> tenu par SIG + suivi satellite annuel du couvert.",
     "Reconduire les <b>enquêtes ménages</b> (cuisson, accès) sur un pas de temps régulier.",
     "Réseau de <b>stations climatiques</b> pérenne ; ce tableau de bord actualisé chaque année."],
    "Institut de la statistique, MERF, ministère de l'énergie, partenaires techniques.",
    "<b>tableau de bord actualisé annuellement</b> avec toutes les séries clés.")

st.divider()
st.subheader("Tester ces cibles")
st.markdown(
    "La page **:material/trending_up: Simulation 2030** permet de faire varier l'effort sur chaque "
    "axe et de visualiser la cible atteinte en 2030 : trajectoire « au fil de l'eau » vs « avec effort »."
)

st.divider()
st.subheader("Indicateurs de suivi proposés")
cc1, cc2 = st.columns(2)
cc1.markdown(
    """
| Indicateur | Actuel | Cible 2030 |
|---|---|---|
| Accès électricité rural | 25 % (2022) | **60 %** |
| Ruraux sans électricité | ~3,7 M | **< 2 M** |
| Accès cuisson propre rural | 0,9 % (2022) | **15 %** |
"""
)
cc2.markdown(
    """
| Indicateur | Actuel | Cible 2030 |
|---|---|---|
| Ménages au bois / charbon | 89 % (2017) | **< 70 %** |
| Surface forestière nationale | 12 060 km² (2021) | **perte nette nulle** |
| Superficie classée : Savanes | 92 km² | **en hausse** |
"""
)
st.info("Détail complet : `notebooks/07_synthese_recommandations.ipynb` · `reports/rapport_powerpoint.txt` "
        "(téléchargeable depuis la page Méthodologie).")
source("Synthèse des analyses · articulation avec les orientations nationales "
       "(accès universel 2030, électrification décentralisée type CIZO / AT2ER, solaire de Blitta, reboisement MERF)")
