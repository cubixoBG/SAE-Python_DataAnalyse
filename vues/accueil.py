"""Page d'accueil : le récit en gros chiffres, puis les écarts et la carte."""

import streamlit as st

from brfss.graphiques import FabriqueGraphiques
from brfss.indicateurs import FACTEURS, INDICATEURS
from brfss.variables import LIBELLES, NOMS_ETATS
from interface.composants import (
    ambiance,
    filtres_courants,
    nombre_fr,
    rappel_filtres,
)
from interface.design import (
    CarteChiffre,
    CarteEcart,
    cartes_chiffres,
    cartes_ecarts,
    classement,
    entete,
    section,
)
from interface.donnees import donnees_ou_arret, ecarts, moyenne, part

donnees = donnees_ou_arret()
filtres = filtres_courants()
solitude = INDICATEURS["solitude"]
mal_etre = INDICATEURS["mal_etre_categorie"]

# --- Le récit : une phrase calculée sur les données ---
part_seuls = part(filtres, solitude.colonne, solitude.cible, None).iloc[0]
if part_seuls["effectif"] and part_seuls["pourcentage"] > 0:
    sur = round(100 / part_seuls["pourcentage"])
    titre = (
        f'<span class="degrade">1 adulte sur {sur}</span> '
        "se sent seul la plupart du temps."
    )
else:
    titre = 'Santé mentale et <span class="degrade">lien social</span>.'

entete(
    f"BRFSS 2024 · {nombre_fr(len(donnees), 0)} adultes interrogés",
    titre,
    "Solitude, soutien émotionnel, satisfaction de vie, jours de mal-être : "
    "ce que disent les adultes américains de leur santé mentale, et ce qui "
    "change selon leur âge, leurs revenus ou leur accès aux soins.",
)
rappel_filtres(filtres)

# --- Chiffres clés ---
section(
    "Chiffres clés",
    "Part des adultes, pondérée pour représenter la population.",
)
cartes = []
for indicateur in INDICATEURS.values():
    resultat = part(filtres, indicateur.colonne, indicateur.cible, None).iloc[0]
    vide = resultat["effectif"] == 0
    cartes.append(
        CarteChiffre(
            titre=indicateur.titre,
            valeur="–" if vide else nombre_fr(resultat["pourcentage"]),
            unite="" if vide else " %",
            legende=f"des adultes {indicateur.libelle_cible}.",
            jauge=0 if vide else resultat["pourcentage"] / 100,
            badge="33 États" if indicateur.module else "Tous les États",
            alerte=""
            if vide or resultat["fiable"]
            else "Moins de 50 répondants : peu fiable.",
        )
    )
jours = moyenne(filtres, "jours_mal_etre", None).iloc[0]
cartes.append(
    CarteChiffre(
        titre="Jours de mal-être",
        valeur="–" if jours["effectif"] == 0 else nombre_fr(jours["moyenne"]),
        unite=" j / mois",
        legende="de mauvaise santé mentale par mois, en moyenne.",
        jauge=0 if jours["effectif"] == 0 else jours["moyenne"] / 30,
        badge="Tous les États",
    )
)
cartes_chiffres(cartes)

# --- Ce qui fait la différence ---
section(
    "Ce qui fait la différence",
    "Les écarts de solitude les plus marqués entre groupes, repérés "
    "automatiquement parmi l'âge, le revenu, l'emploi, l'accès aux soins…",
)
plus_grands = ecarts(filtres, solitude.colonne, solitude.cible, FACTEURS)
if plus_grands:
    cartes_ecarts(
        [
            CarteEcart(
                facteur=LIBELLES[e.facteur].split(" (")[0],
                rapport=f"×{nombre_fr(e.rapport)}",
                phrase=f"plus de solitude fréquente chez « {e.groupe_haut} » "
                f"que chez « {e.groupe_bas} ».",
                groupe_haut=e.groupe_haut,
                valeur_haut=f"{nombre_fr(e.valeur_haut)} %",
                groupe_bas=e.groupe_bas,
                valeur_bas=f"{nombre_fr(e.valeur_bas)} %",
            )
            for e in plus_grands
        ]
    )
else:
    st.info("Pas assez de répondants avec ces filtres pour comparer des groupes.")

# --- Aperçu de la carte ---
section(
    "Le mal-être fréquent, État par État",
    f"Part des adultes qui {mal_etre.libelle_cible}.",
)
par_etat = part(filtres, mal_etre.colonne, mal_etre.cible, "etat")
fiables = par_etat[par_etat["fiable"]]
if fiables.empty:
    st.info("Aucun État n'a assez de répondants avec ces filtres.")
else:
    gauche, droite = st.columns([2.2, 1], gap="large")
    with gauche, st.container(border=True):
        st.plotly_chart(
            FabriqueGraphiques(ambiance()).carte(
                fiables, "pourcentage", "% des adultes"
            ),
            width="stretch",
            config={"displayModeBar": False},
        )
    with droite:
        tete = fiables.sort_values("pourcentage", ascending=False).head(5)
        classement(
            [
                (NOMS_ETATS[str(e)], f"{nombre_fr(v)} %")
                for e, v in zip(tete["etat"], tete["pourcentage"], strict=True)
            ],
            "Les plus touchés",
        )
        st.write("")
        st.page_link(
            "vues/carte.py",
            label="Explorer la carte complète",
            icon=":material/arrow_forward:",
        )

# --- Explorer ---
section("Explorer")
lien_carte, lien_croiseur, lien_methodo = st.columns(3)
with lien_carte:
    st.page_link("vues/carte.py", label="Carte des États", icon=":material/map:")
    st.caption("Comparer les États sur chaque indicateur.")
with lien_croiseur:
    st.page_link(
        "vues/croiseur.py", label="Croiser les variables", icon=":material/insights:"
    )
    st.caption("Âge, revenu, emploi, accès aux soins… face à la santé mentale.")
with lien_methodo:
    st.page_link(
        "vues/methodologie.py", label="Méthodologie", icon=":material/menu_book:"
    )
    st.caption("D'où viennent les chiffres, et leurs limites.")
