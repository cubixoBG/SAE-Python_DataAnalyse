"""Page d'accueil : présentation et chiffres clés."""

import streamlit as st

from brfss.indicateurs import INDICATEURS
from interface.composants import filtres_courants, nombre_fr, rappel_filtres
from interface.donnees import donnees_ou_arret, moyenne, part

donnees_ou_arret()
filtres = filtres_courants()

st.title("Santé mentale et lien social aux États-Unis")
st.markdown(
    "Qui se sent seul, peu soutenu ou insatisfait de sa vie ? Cette application "
    "explore les réponses de **457 670 adultes** interrogés en 2024 par le "
    "*Behavioral Risk Factor Surveillance System* (BRFSS) du CDC, selon leur "
    "profil et leur accès aux soins."
)
rappel_filtres(filtres)

st.subheader("Chiffres clés")
st.caption(
    "Part des adultes, pondérée pour représenter la population. "
    "Solitude, soutien et satisfaction : 33 États ; mal-être : tous les États."
)

colonnes = st.columns(len(INDICATEURS) + 1)
for colonne, indicateur in zip(colonnes, INDICATEURS.values(), strict=False):
    resultat = part(filtres, indicateur.colonne, indicateur.cible, None).iloc[0]
    with colonne:
        if resultat["effectif"] == 0:
            st.metric(indicateur.titre, "–", border=True)
            st.caption("Aucun répondant avec ces filtres.")
            continue
        st.metric(
            indicateur.titre,
            f"{nombre_fr(resultat['pourcentage'])} %",
            border=True,
        )
        st.caption(f"des adultes {indicateur.libelle_cible}.")
        if not resultat["fiable"]:
            st.caption(":warning: Moins de 50 répondants : chiffre peu fiable.")

jours = moyenne(filtres, "jours_mal_etre", None).iloc[0]
with colonnes[-1]:
    valeur = "–" if jours["effectif"] == 0 else nombre_fr(jours["moyenne"])
    st.metric("Jours de mal-être", valeur, border=True)
    st.caption("jours de mauvaise santé mentale par mois, en moyenne.")

st.subheader("Explorer")
lien_carte, lien_croiseur, lien_methodo = st.columns(3)
with lien_carte:
    st.page_link("vues/carte.py", label="Carte des États", icon=":material/map:")
    st.caption("Comparer les États sur un indicateur.")
with lien_croiseur:
    st.page_link(
        "vues/croiseur.py", label="Croiser les variables", icon=":material/insights:"
    )
    st.caption("Âge, revenu, emploi, accès aux soins… face à la santé mentale.")
with lien_methodo:
    st.page_link(
        "vues/methodologie.py", label="Méthodologie", icon=":material/menu_book:"
    )
    st.caption("D'où viennent les chiffres et leurs limites.")
