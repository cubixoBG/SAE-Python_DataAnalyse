"""Croisement d'un indicateur de santé mentale avec un facteur."""

import streamlit as st

from brfss.graphiques import FabriqueGraphiques
from brfss.indicateurs import FACTEURS, INDICATEURS
from brfss.variables import LIBELLES
from interface.composants import (
    ambiance,
    filtres_courants,
    mise_en_forme,
    rappel_filtres,
    tableau_exportable,
)
from interface.design import entete
from interface.donnees import donnees_ou_arret, moyenne, part, repartition

JOURS = "jours_mal_etre"
TITRES = {**{c: i.titre for c, i in INDICATEURS.items()}, JOURS: "Jours de mal-être"}
REPARTITION, PART = "Répartition des réponses", "Part défavorable"

donnees = donnees_ou_arret()
filtres = filtres_courants()
fabrique = FabriqueGraphiques(ambiance())

entete(
    "Croiser les variables",
    'Qui est <span class="degrade">le plus touché</span>&nbsp;?',
    "Choisissez un indicateur de santé mentale et un facteur : âge, revenu, "
    "emploi, accès aux soins, ou un autre indicateur.",
)
rappel_filtres(filtres)

with st.container(border=True):
    gauche, milieu, droite = st.columns([1, 1, 1.1])
    with gauche:
        choix = st.selectbox(
            "Indicateur de santé mentale",
            list(TITRES),
            format_func=TITRES.get,
            key="croiseur_indicateur",
        )
    with milieu:
        autres = [c for c in INDICATEURS if c != choix and choix != JOURS]
        facteur = st.selectbox(
            "Selon",
            list(FACTEURS) + autres,
            format_func=lambda c: LIBELLES[c].split(" (")[0],
            key="croiseur_facteur",
        )
    with droite:
        vue = st.segmented_control(
            "Affichage",
            [REPARTITION, PART],
            default=REPARTITION,
            disabled=choix == JOURS,
            required=True,
        )
libelle_facteur = LIBELLES[facteur]

if choix == JOURS:
    resultat = moyenne(filtres, JOURS, facteur)
    fiables = resultat[resultat["fiable"]]
    titre = f"Jours de mauvaise santé mentale par mois, selon : {libelle_facteur}"
    figure = fabrique.barres(
        fiables, "moyenne", facteur, "Jours par mois (moyenne)"
    )
    renommage = {facteur: libelle_facteur, "moyenne": "Jours par mois (moyenne)"}
else:
    indicateur = INDICATEURS[choix]
    if vue == PART:
        resultat = part(filtres, indicateur.colonne, indicateur.cible, facteur)
        fiables = resultat[resultat["fiable"]]
        titre = (
            f"Part des adultes qui {indicateur.libelle_cible}, "
            f"selon : {libelle_facteur}"
        )
        figure = fabrique.barres(
            fiables, "pourcentage", facteur, "% des adultes", " %"
        )
        renommage = {facteur: libelle_facteur, "pourcentage": "% des adultes"}
    else:
        resultat = repartition(filtres, indicateur.colonne, facteur)
        fiables = resultat[resultat["fiable"]]
        titre = f"{indicateur.titre}, selon : {libelle_facteur}"
        figure = fabrique.repartition(
            fiables,
            indicateur,
            list(donnees[indicateur.colonne].cat.categories),
            facteur,
        )
        renommage = {
            facteur: libelle_facteur,
            indicateur.colonne: indicateur.titre,
            "pourcentage": "% du groupe",
        }

if fiables.empty:
    st.warning("Aucun groupe n'a assez de répondants avec ces filtres.")
    st.stop()

with st.container(border=True):
    st.markdown(f"**{titre}**")
    st.plotly_chart(figure, width="stretch", config={"displayModeBar": False})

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
