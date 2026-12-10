"""Carte des États pour un indicateur de santé mentale."""

import streamlit as st

from brfss.graphiques import FabriqueGraphiques
from brfss.indicateurs import INDICATEURS
from brfss.variables import NOMS_ETATS
from interface.composants import (
    filtres_courants,
    mise_en_forme,
    nombre_fr,
    rappel_filtres,
    tableau_exportable,
)
from interface.donnees import donnees_ou_arret, moyenne, part

JOURS = "jours_mal_etre"
TITRES = {**{c: i.titre for c, i in INDICATEURS.items()}, JOURS: "Jours de mal-être"}

donnees_ou_arret()
filtres = filtres_courants()

st.title("Carte des États")
rappel_filtres(filtres)

choix = st.selectbox(
    "Indicateur",
    list(TITRES),
    format_func=TITRES.get,
    index=len(TITRES) - 1,
    key="carte_indicateur",
)

if choix == JOURS:
    resultat = moyenne(filtres, JOURS, "etat")
    colonne, unite, titre_echelle = "moyenne", " jours", "Jours / mois"
    titre = "Nombre moyen de jours de mauvaise santé mentale par mois, par État"
    module = False
else:
    indicateur = INDICATEURS[choix]
    resultat = part(filtres, indicateur.colonne, indicateur.cible, "etat")
    colonne, unite, titre_echelle = "pourcentage", " %", "% des adultes"
    titre = f"Part des adultes qui {indicateur.libelle_cible}, par État"
    module = indicateur.module

fiables = resultat[resultat["fiable"]]
if fiables.empty:
    st.warning("Aucun État n'a assez de répondants avec ces filtres.")
    st.stop()

st.subheader(titre)
st.plotly_chart(
    FabriqueGraphiques().carte(fiables, colonne, titre_echelle), width="stretch"
)

notes = ["En gris : moins de 50 répondants avec ces filtres"]
if module:
    notes.append(
        "ou question non posée dans l'État (module optionnel, posé dans 33 États)"
    )
st.caption(
    " ".join(notes)
    + ". Porto Rico, Guam et les îles Vierges ne figurent pas sur la carte : "
    "voir le tableau."
)

classement = fiables.sort_values(colonne, ascending=False)
haut, bas = st.columns(2)
for bloc, extrait, intitule in (
    (haut, classement.head(3), "Les plus élevés"),
    (bas, classement.tail(3).iloc[::-1], "Les plus bas"),
):
    with bloc:
        st.markdown(f"**{intitule}**")
        for _, ligne in extrait.iterrows():
            nom = NOMS_ETATS.get(str(ligne["etat"]), ligne["etat"])
            st.markdown(f"- {nom} : {nombre_fr(ligne[colonne])}{unite}")

tableau = resultat.assign(etat=resultat["etat"].astype(str).map(NOMS_ETATS))
tableau_exportable(
    mise_en_forme(
        tableau.sort_values(colonne, ascending=False),
        {"etat": "État", colonne: titre_echelle},
    ),
    f"carte_{choix}.csv",
)
