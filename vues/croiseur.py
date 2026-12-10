"""Croisement d'un indicateur de santé mentale avec un facteur."""

import streamlit as st

from brfss.graphiques import FabriqueGraphiques
from brfss.indicateurs import FACTEURS, INDICATEURS
from brfss.variables import LIBELLES
from interface.composants import (
    filtres_courants,
    mise_en_forme,
    rappel_filtres,
    tableau_exportable,
)
from interface.donnees import donnees_ou_arret, moyenne, part, repartition

JOURS = "jours_mal_etre"
TITRES = {**{c: i.titre for c, i in INDICATEURS.items()}, JOURS: "Jours de mal-être"}
REPARTITION, PART = "Répartition des réponses", "Part des réponses défavorables"

donnees = donnees_ou_arret()
filtres = filtres_courants()
fabrique = FabriqueGraphiques()

st.title("Croiser les variables")
rappel_filtres(filtres)

gauche, droite = st.columns(2)
with gauche:
    choix = st.selectbox(
        "Indicateur de santé mentale",
        list(TITRES),
        format_func=TITRES.get,
        key="croiseur_indicateur",
    )
with droite:
    autres = [c for c in INDICATEURS if c != choix and choix != JOURS]
    facteurs = list(FACTEURS) + autres
    facteur = st.selectbox(
        "Selon…",
        facteurs,
        format_func=lambda c: LIBELLES[c].split(" (")[0],
        key="croiseur_facteur",
    )
libelle_facteur = LIBELLES[facteur]

if choix == JOURS:
    resultat = moyenne(filtres, JOURS, facteur)
    fiables = resultat[resultat["fiable"]]
    st.subheader(f"Jours de mauvaise santé mentale par mois selon : {libelle_facteur}")
    figure = fabrique.barres(
        fiables, "moyenne", facteur, "Jours par mois (moyenne)", libelle_facteur
    )
    renommage = {facteur: libelle_facteur, "moyenne": "Jours par mois (moyenne)"}
else:
    indicateur = INDICATEURS[choix]
    vue = st.segmented_control("Affichage", [REPARTITION, PART], default=REPARTITION)
    if vue == PART:
        resultat = part(filtres, indicateur.colonne, indicateur.cible, facteur)
        fiables = resultat[resultat["fiable"]]
        st.subheader(
            f"Part des adultes qui {indicateur.libelle_cible}, "
            f"selon : {libelle_facteur}"
        )
        figure = fabrique.barres(
            fiables, "pourcentage", facteur, "% des adultes", libelle_facteur, " %"
        )
        renommage = {facteur: libelle_facteur, "pourcentage": "% des adultes"}
    else:
        resultat = repartition(filtres, indicateur.colonne, facteur)
        fiables = resultat[resultat["fiable"]]
        st.subheader(f"{indicateur.titre} selon : {libelle_facteur}")
        figure = fabrique.repartition(
            fiables,
            indicateur,
            list(donnees[indicateur.colonne].cat.categories),
            facteur,
            libelle_facteur,
        )
        renommage = {
            facteur: libelle_facteur,
            indicateur.colonne: indicateur.titre,
            "pourcentage": "% du groupe",
        }

if fiables.empty:
    st.warning("Aucun groupe n'a assez de répondants avec ces filtres.")
    st.stop()

st.plotly_chart(figure, width="stretch")

exclus = sorted(set(resultat.loc[~resultat["fiable"], facteur].astype(str)))
legende = (
    "Pourcentages pondérés pour représenter la population adulte. "
    "Un lien entre deux variables ne prouve pas que l'une cause l'autre."
)
if choix in INDICATEURS and INDICATEURS[choix].module:
    legende += " Question posée dans 33 États seulement."
if exclus:
    legende += f" Groupes masqués (moins de 50 répondants) : {', '.join(exclus)}."
st.caption(legende)

tableau_exportable(
    mise_en_forme(resultat, renommage), f"croisement_{choix}_{facteur}.csv"
)
