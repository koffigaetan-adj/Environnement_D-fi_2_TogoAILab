"""Page 7 · Méthodologie, sources & téléchargements."""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

import streamlit as st  # noqa: E402

from _shared import (GITHUB_URL, PPTX_URL, REPO_URL, download_buttons,  # noqa: E402
                     set_accent, source)

set_accent("methodo")

st.title(":material/menu_book: Méthodologie, sources & données")
st.caption("D'où viennent les chiffres, ce que couvrent les séries, et ce qu'elles ne permettent pas de dire.")

lc1, lc2 = st.columns(2)
lc1.link_button("Code source (GitHub)", REPO_URL or GITHUB_URL,
                icon=":material/code:", use_container_width=True)
lc2.link_button("Rapport d'analyse (présentation en ligne)", PPTX_URL or REPO_URL or GITHUB_URL,
                icon=":material/slideshow:", use_container_width=True,
                disabled=not PPTX_URL, help=None if PPTX_URL else "Lien à ajouter")
st.caption("Deux rapports : le **rapport d'analyse** est la présentation (PPTX) ; le **rapport "
           "détaillé** est le PDF (couverture + une section par analyse).")

st.subheader("Sources et couverture")
st.markdown(
    """
| Source | Contenu | Période | Provenance |
|---|---|---|---|
| `indicators-tgo.csv` | Accès électricité & cuisson (rural/urbain), renouvelables, GES secteur énergie, cuisson des ménages, forêt, population | 1960-2023 selon l'indicateur | Banque Mondiale (World Development Indicators) |
| `observationdata-yvlucze.csv` | Températures mensuelles min/max, 10 villes | 2013-2019 (jeu complet) | Relevés météo Togo |
| `observationdata-xorttne.csv` | Émissions de GES directes par secteur × gaz | 2018 (année unique) | Inventaire national GES |
| `emissions-…-energie…csv` | CO₂ du secteur électrique | 1970-2022 | Banque Mondiale |
| `energies-renouvelables…csv` | Combustibles renouvelables & déchets (% énergie) | jusqu'à 2014 | Banque Mondiale |
| `file-zones-protegees-forets-classees…csv` | 53 forêts classées / zones protégées, géométries WKT | photo 2024 | Cadastre forestier (MERF) |
| `zones-protegees-forets-classees.csv` | Dictionnaire de champs du fichier ci-dessus | : | MERF |
"""
)
source("Fichiers d'origine dans `data/raw/` : non modifiés.")

st.subheader("Chaîne de traitement")
st.markdown(
    """
1. **`00_exploration`** : contrôle de chaque source (structure, types, trous, plages de dates).
2. **`01_nettoyage_export`** : seul producteur de `data/processed/` : 12 fichiers *tidy*
   (français, `snake_case`). Le fichier brut d'indicateurs contenait ~18 000 lignes
   strictement dupliquées → dédoublonné.
3. **`02` → `06`** : une analyse par objectif du défi (visuels Plotly).
4. **`07_synthese_recommandations`** : agrégation + recommandations.
5. Ce **dashboard** et le **rapport** ne lisent que `data/processed/`.
"""
)

st.subheader("Choix méthodologiques notables")
st.markdown(
    """
- **Superficies des forêts** recalculées depuis les géométries WKT (reprojection **UTM 31N / EPSG:32631**).
- **`annee_creation`** extraite d'un texte très sale (`Nsp`, `Jadis`, `1700`…) → 16/53 valeurs manquantes.
- **Émissions en CO₂-équivalent** : le « Total » de l'inventaire additionne des masses de gaz
  différents. On recalcule avec les potentiels de réchauffement **GWP 100 ans (GIEC AR5)** :
  CO₂ × 1, CH₄ × 28, N₂O × 265.
- **Demande de bois-énergie** : estimation en ordre de grandeur (population rurale × 0,5-1,5 kg/j,
  fourchette FAO Afrique subsaharienne).
- **Clé `id`** commune à `forets.csv` et `forets.geojson` pour une jointure fiable sur la carte.
"""
)

st.subheader("Limites assumées")
st.markdown(
    """
- **Fiabilité du réseau** : 2 points d'enquête (2009, 2016) → aucune tendance, lecture en ordre de grandeur.
- **Climat** : série de 7 ans (2013-2019) : insuffisante pour un diagnostic climatique.
- **Cuisson des ménages** : 2 enquêtes seulement (2014, 2017).
- **Émissions** : inventaire 2018 unique.
- **Lien bois → déforestation** : établi qualitativement, **non chiffrable au km² près** avec ces données.
- Les frontières et fonds de carte n'utilisent que des fichiers locaux (`data/togo_boundary.geojson`).
"""
)

st.divider()
st.subheader("Télécharger les données")
st.caption("Les 12 fichiers `data/processed/`, produits par `notebooks/01_nettoyage_export.ipynb`.")
download_buttons(report=False)
