# Défi 2 · Togo AILab : Énergie, Climat & Forêts

Diagnostic outillé de la transition énergétique togolaise : accès à l'électricité,
énergie des ménages, émissions de GES, climat et aires protégées. Le projet livre
**un tableau de bord interactif** (Streamlit) et **un rapport PowerPoint**.

Réalisé par **Gaëtan Adjaï** -
[GitHub](https://github.com/koffigaetan-adj) ·
[LinkedIn](https://www.linkedin.com/in/gaetanadjai/)

---

## Livrables

| Livrable | Emplacement |
|---|---|
| Tableau de bord interactif | `dashboard/` (voir `dashboard/README.md`) |
| Rapport détaillé (PDF) | `reports/Rapport_Defi2_Togo.pdf` · `python reports/build_pdf.py` |
| Présentation (PPTX, 10 diapos) | `reports/Rapport_Defi2_Togo.pptx` · `python reports/build_pptx.py` |
| Script détaillé du rapport | `reports/rapport_powerpoint.txt` |
| Figures exportées | `reports/figures/` (30 PNG + HTML) |
| Archive à rendre | `Defi2_Togo_dashboard.zip` (générée par `python package_dashboard.py`) |

---

## Structure

```
data/raw/            7 CSV d'origine, non modifiés
data/processed/      12 fichiers tidy, produits par notebooks/01_nettoyage_export.ipynb
data/togo_boundary.geojson   contour national du Togo (carte hors ligne du dashboard)
notebooks/           00 → 07 : exploration, nettoyage, 5 analyses, synthèse
src/                 loaders / cleaning / viz · partagés notebooks + dashboard
dashboard/           application Streamlit (routeur Accueil.py + views/)
reports/             rapport .pptx, script .txt, build_pptx.py, figures/
tests/               pytest : chargeurs (src) + fumée des pages du dashboard
```

## Installation

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows  (source .venv/bin/activate sous Linux/macOS)
pip install -r requirements.txt
```

> Windows + Smart App Control : `pyarrow` peut être bloqué. Le projet reste en
> `pandas < 3` et n'en a pas besoin ; si `pip` le réinstalle via streamlit,
> `pip uninstall -y pyarrow`.

## Utilisation

**1. Produire les données traitées** · exécuter les notebooks dans l'ordre
(`00` → `07`). `01_nettoyage_export.ipynb` écrit `data/processed/`.

**2. Lancer le tableau de bord**

```bash
streamlit run dashboard/Accueil.py
```

Ou en conteneur : `docker build -t togo-dashboard . && docker run -p 8501:8501 togo-dashboard`

**3. (Re)générer le rapport PowerPoint**

```bash
python reports/build_pptx.py
```

**4. Tests**

```bash
pytest tests/
```

## Analyses (`notebooks/`)

| # | Notebook | Objet |
|---|---|---|
| 00 | exploration | contrôle des 6 sources (structure, trous, plages de dates) |
| 01 | nettoyage_export | **seul producteur** de `data/processed/` |
| 02 | acces_electricite | villes vs villages, fiabilité, trajectoire 2030 |
| 03 | energie_menages | dépendance bois / charbon, impact sur la forêt |
| 04 | emissions_ges | part du secteur énergie (masse vs CO₂-équivalent) |
| 05 | climat_temperatures | gradient Sud → Nord, saisonnalité, lien énergie |
| 06 | forets_cartographie | carte des 53 aires protégées, vulnérabilité |
| 07 | synthese_recommandations | agrégation + 5 axes stratégiques |
| 08 | simulation_2030 | projection à 2030 : au fil de l'eau vs avec effort |

## Résultats clés

- Accès électricité 2022 : **57 %** national · **96 % ville / 25 % village** (écart +72 pts).
- **89 %** des ménages cuisinent au bois ou au charbon ; cuisson propre rurale **0,9 %**.
- Forêt : **−1 550 km²** depuis 1990 (≈ 50 km²/an), 25 % → 22 % du territoire.
- Émissions : l'énergie = 6 % en masse brute mais **~27 % en CO₂-équivalent**.
- Climat : il fait le plus chaud (Savanes, ~40 °C) là où l'accès est le plus faible.
- 53 aires protégées = 915 km² (7,5 % de la forêt), réseau figé depuis ~1955.

**Fil rouge : le déficit énergétique togolais est rural et concentré au Nord, et il se paie sur la forêt.**

## Sources (`data/raw/`)

| Fichier | Contenu | Période |
|---|---|---|
| `indicators-tgo.csv` | Indicateurs Banque Mondiale (accès, cuisson, GES, renouvelables, forêt, population) | 1960-2023 selon l'indicateur |
| `observationdata-yvlucze.csv` | Températures mensuelles min/max, 10 villes | 2013-2019 (complet) |
| `observationdata-xorttne.csv` | Émissions GES directes par secteur × gaz | 2018 |
| `emissions-…-energie-mt-co2e-.csv` | CO₂ du secteur électrique | 1970-2022 |
| `energies-renouvelables-…csv` | Combustibles renouvelables & déchets (% énergie) | jusqu'à 2014 |
| `file-zones-protegees-forets-classees-…csv` | 53 forêts classées (géométries WKT) | photo 2024 |
| `zones-protegees-forets-classees.csv` | Dictionnaire de champs du fichier ci-dessus | n/a |

## Limites assumées

Fiabilité réseau : 2 points d'enquête (2009, 2016). Climat : 7 ans. Cuisson des
ménages : 2 enquêtes (2014, 2017). Émissions : inventaire 2018 unique, exprimé en
masses de gaz. Lien bois → déforestation : établi qualitativement, non chiffrable
au km² près.
