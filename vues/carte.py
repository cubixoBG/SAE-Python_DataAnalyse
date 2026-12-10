"""Carte des États pour un indicateur de santé mentale."""

import streamlit as st

from brfss.graphiques import FabriqueGraphiques
from brfss.indicateurs import INDICATEURS
from brfss.variables import NOMS_ETATS
from interface.composants import (
    ambiance,
    filtres_courants,
    mise_en_forme,
    nombre_fr,
    rappel_filtres,
    tableau_exportable,
)
from interface.design import classement, entete
from interface.donnees import donnees_ou_arret, moyenne, part

JOURS = "jours_mal_etre"
TITRES = {**{c: i.titre for c, i in INDICATEURS.items()}, JOURS: "Jours de mal-être"}

donnees_ou_arret()
filtres = filtres_courants()

entete(
    "Carte des États",
    'Où la santé mentale <span class="degrade">va-t-elle le moins bien</span>&nbsp;?',
    "Choisissez un indicateur : chaque État est coloré selon sa valeur. "
    "Survolez un État pour voir le détail.",
)
rappel_filtres(filtres)

choix = st.segmented_control(
    "Indicateur",
    list(TITRES),
    format_func=TITRES.get,
    default=JOURS,
    key="carte_indicateur",
    required=True,
)

if choix == JOURS:
    resultat = moyenne(filtres, JOURS, "etat")
    colonne, unite, titre_echelle = "moyenne", " j", "Jours / mois"
    titre = "Nombre moyen de jours de mauvaise santé mentale par mois"
    module = False
else:
    indicateur = INDICATEURS[choix]
    resultat = part(filtres, indicateur.colonne, indicateur.cible, "etat")
    colonne, unite, titre_echelle = "pourcentage", " %", "% des adultes"
    titre = f"Part des adultes qui {indicateur.libelle_cible}"
    module = indicateur.module

fiables = resultat[resultat["fiable"]]
if fiables.empty:
    st.warning("Aucun État n'a assez de répondants avec ces filtres.")
    st.stop()

gauche, droite = st.columns([2.6, 1], gap="large")
with gauche, st.container(border=True):
    st.markdown(f"**{titre}**")
    st.plotly_chart(
        FabriqueGraphiques(ambiance()).carte(fiables, colonne, titre_echelle),
        width="stretch",
        config={"displayModeBar": False},
    )
    notes = "États grisés : moins de 50 répondants avec ces filtres"
    if module:
        notes += ", ou question non posée (module optionnel, 33 États)"
    st.caption(
        notes + ". Porto Rico, Guam et les îles Vierges sont dans le tableau."
    )

tries = fiables.sort_values(colonne, ascending=False)


def lignes(extrait):
    """(nom de l'État, valeur formatée) pour le classement."""
    return [
        (NOMS_ETATS.get(str(e), str(e)), f"{nombre_fr(v)}{unite}")
        for e, v in zip(extrait["etat"], extrait[colonne], strict=True)
    ]


with droite:
    classement(lignes(tries.head(5)), "Valeurs les plus élevées")
    st.write("")
    classement(lignes(tries.tail(5).iloc[::-1]), "Valeurs les plus basses")

tableau = resultat.assign(etat=resultat["etat"].astype(str).map(NOMS_ETATS))
tableau_exportable(
    mise_en_forme(
        tableau.sort_values(colonne, ascending=False),
        {"etat": "État", colonne: titre_echelle},
    ),
    f"carte_{choix}.csv",
)
