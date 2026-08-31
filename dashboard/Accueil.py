"""Dashboard Défi 2 Togo AILab · Énergie, Climat & Forêts.

Point d'entrée / routeur.  Lancement :  streamlit run dashboard/Accueil.py
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))

import streamlit as st  # noqa: E402

from _shared import boot  # noqa: E402

boot()

pages = [
    st.Page("views/home.py", title="Accueil", icon=":material/home:", default=True),
    st.Page("views/electricite.py", title="Accès électricité", icon=":material/bolt:"),
    st.Page("views/menages.py", title="Énergie des ménages", icon=":material/local_fire_department:"),
    st.Page("views/ges.py", title="Émissions GES", icon=":material/factory:"),
    st.Page("views/climat.py", title="Climat", icon=":material/thermostat:"),
    st.Page("views/forets.py", title="Forêts protégées", icon=":material/forest:"),
    st.Page("views/recommandations.py", title="Recommandations", icon=":material/flag:"),
    st.Page("views/simulation.py", title="Simulation 2030", icon=":material/trending_up:"),
    st.Page("views/methodo.py", title="Méthodologie", icon=":material/menu_book:"),
]

st.navigation(pages).run()
