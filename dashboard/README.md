# Dashboard · Défi 2 Togo AILab

Tableau de bord interactif : accès à l'électricité, énergie des ménages, émissions
GES, climat, forêts protégées, recommandations et simulation 2030.

## Lancer

```bash
pip install -r requirements.txt
streamlit run dashboard/Accueil.py
```

Ou avec Docker :

```bash
docker build -t togo-dashboard .
docker run -p 8501:8501 togo-dashboard
```

## Structure

```
dashboard/
  Accueil.py        routeur (st.navigation) · point d'entrée
  _shared.py        thème, en-tête, helpers (load, show, interpret, togo_map…)
  assets/           armoiries du Togo (logo + favicon)
  views/            une page par onglet
      home · electricite · menages · ges · climat
      forets · recommandations · simulation · methodo
```

Les pages lisent uniquement `data/processed/` (produit par
`notebooks/01_nettoyage_export.ipynb`). La carte du Togo utilise
`data/togo_boundary.geojson` (contour embarqué, aucun fond de carte distant).

## Interactions

- **Année de référence** (page Accès électricité) · recalcule les indicateurs.
- **Filtre région** persistant + **recherche d'une forêt** (page Forêts).
- **Comparateur de villes** (page Climat).
- **Simulation 2030** · curseurs d'effort → trajectoires « au fil de l'eau » vs
  « avec effort », co-bénéfice CO₂.
- **Téléchargements** des données et du rapport (page Méthodologie).

## Tests

```bash
pytest tests/
```
