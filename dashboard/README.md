# Défi 2 · Togo AILab — Tableau de bord (Énergie, Climat & Forêts)

Tableau de bord interactif **Streamlit** sur la transition énergétique togolaise :
accès à l'électricité, énergie des ménages, émissions de GES, climat, forêts
protégées, recommandations et simulation 2030.

Réalisé par **Gaëtan Adjaï** —
[GitHub](https://github.com/koffigaetan-adj) ·
[LinkedIn](https://www.linkedin.com/in/gaetanadjai/)

> Ce dépôt ne contient **que l'application de visualisation**. L'analyse complète
> (notebooks `.ipynb`, données brutes, scripts de génération du rapport) se trouve
> sur le dépôt du projet sur GitHub.

---

## Lancer le dashboard

### En local

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows  ·  source .venv/bin/activate sous Linux/macOS
pip install -r requirements.txt
streamlit run dashboard/Accueil.py
```

L'application s'ouvre sur <http://localhost:8501>.

> **Windows + Smart App Control** : `pyarrow` (dépendance transitive de Streamlit)
> peut être bloqué. Le projet reste en `pandas < 3` et n'en a pas besoin —
> `pip uninstall -y pyarrow` s'il est réinstallé.

### Avec Docker

```bash
docker build -t togo-dashboard .
docker run -p 8501:8501 togo-dashboard
```

---

## Structure du dépôt

```
dashboard/
  Accueil.py        routeur (st.navigation) · point d'entrée
  _shared.py        thème, en-tête, helpers (load, show, interpret, togo_map…)
  assets/           armoiries du Togo (logo + favicon)
  views/            une page par onglet :
                    home · electricite · menages · ges · climat
                    forets · recommandations · simulation · methodo
src/                loaders / cleaning / viz — utilisés par le dashboard
data/processed/     12 fichiers tidy lus par les pages (CSV + GeoJSON)
data/togo_boundary.geojson   contour national (carte hors ligne, aucun fond distant)
reports/            Rapport_Analyse_Defi2_TogoAILab.gaetan.adjai.pdf (rapport d'analyse ; lien sur la page Méthodologie)
tests/              pytest — fumée des 9 pages + contrôles des données
.streamlit/         thème et configuration serveur
Dockerfile          image de déploiement
```

---

## Pages

| Page | Contenu |
|---|---|
| Accueil | synthèse et chiffres clés |
| Accès électricité | ville vs village, fiabilité réseau, sélecteur d'année de référence |
| Énergie des ménages | dépendance bois / charbon, cuisson propre |
| Émissions GES | part du secteur énergie (masse vs CO₂-équivalent) |
| Climat | gradient Sud → Nord, saisonnalité, comparateur de villes |
| Forêts protégées | carte des 53 aires protégées, filtre région + recherche |
| Recommandations | 5 axes stratégiques |
| Simulation 2030 | curseurs d'effort → trajectoires « au fil de l'eau » vs « avec effort » |
| Méthodologie | sources, limites, export des données, liens vers le rapport d'analyse et le code |

Chaque page propose un bouton **« Exporter cette vue (CSV) »** reflétant les filtres actifs.

---

## Tests

```bash
pytest tests/
```

`test_dashboard.py` : chaque page doit s'exécuter sans exception (tests fumée).
`test_loaders.py` : intégrité des fichiers `data/processed/`.

---

## Résultats clés

- Accès électricité 2022 : **57 %** national · **96 % ville / 25 % village** (écart +72 pts).
- **89 %** des ménages cuisinent au bois ou au charbon ; cuisson propre rurale **0,9 %**.
- Forêt : **−1 550 km²** depuis 1990 (≈ 50 km²/an), 25 % → 22 % du territoire.
- Émissions : l'énergie = 6 % en masse brute mais **~27 % en CO₂-équivalent**.
- Climat : il fait le plus chaud (Savanes, ~40 °C) là où l'accès est le plus faible.
- 53 aires protégées = 915 km² (7,5 % de la forêt), réseau figé depuis ~1955.

**Fil rouge : le déficit énergétique togolais est rural et concentré au Nord, et il se paie sur la forêt.**
