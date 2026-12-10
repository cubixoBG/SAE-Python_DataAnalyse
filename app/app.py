"""Point d'entrée de l'application Streamlit.

Lancement, depuis la racine du dépôt : ``streamlit run app/app.py``
"""

import streamlit as st

from interface.composants import barre_filtres
from interface.design import injecter_css
from interface.donnees import donnees_ou_arret

st.set_page_config(
    page_title="Santé mentale aux États-Unis · BRFSS 2024",
    page_icon=":material/psychology:",
    layout="wide",
)

PAGES = [
    st.Page("vues/accueil.py", title="Accueil", icon=":material/home:", default=True),
    st.Page("vues/carte.py", title="Carte des États", icon=":material/map:"),
    st.Page(
        "vues/croiseur.py", title="Croiser les variables", icon=":material/insights:"
    ),
    st.Page(
        "vues/methodologie.py", title="Méthodologie", icon=":material/menu_book:"
    ),
]
page = st.navigation(PAGES, position="top")

injecter_css()
barre_filtres(donnees_ou_arret())
page.run()
