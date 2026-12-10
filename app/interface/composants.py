"""Composants Streamlit partagés par les pages."""

import pandas as pd
import streamlit as st

from brfss.filtres import COLONNES_FILTRABLES, Filtres
from brfss.indicateurs import CLAIR, SOMBRE, Ambiance
from brfss.variables import LIBELLES, NOMS_ETATS

CLE_FILTRE = "filtre_{}"


def barre_filtres(donnees: pd.DataFrame) -> None:
    """Affiche les filtres globaux dans la barre latérale.

    Les choix sont gardés dans ``st.session_state`` et partagés par toutes
    les pages (la barre est affichée par ``app.py`` à chaque exécution).
    """
    with st.sidebar:
        st.header(":material/tune: Filtres")
        st.caption("Appliqués à toutes les pages. Vide = tous les adultes.")
        for colonne in COLONNES_FILTRABLES:
            options = list(donnees[colonne].cat.categories)
            st.multiselect(
                LIBELLES[colonne],
                options,
                key=CLE_FILTRE.format(colonne),
                format_func=(lambda c: NOMS_ETATS.get(c, c))
                if colonne == "etat"
                else str,
                placeholder="Tous",
            )
        st.button(
            "Réinitialiser",
            icon=":material/restart_alt:",
            on_click=_reinitialiser,
            disabled=not filtres_courants().actifs,
            width="stretch",
        )
        st.caption(
            "Source : CDC, *Behavioral Risk Factor Surveillance System* 2024. "
            "Résultats pondérés."
        )


def _reinitialiser() -> None:
    """Vide tous les filtres."""
    for colonne in COLONNES_FILTRABLES:
        st.session_state[CLE_FILTRE.format(colonne)] = []


def ambiance() -> Ambiance:
    """Couleurs de structure du thème affiché (sombre par défaut)."""
    return CLAIR if st.context.theme.type == "light" else SOMBRE


def filtres_courants() -> Filtres:
    """Filtres choisis dans la barre latérale."""
    return Filtres.depuis_dict(
        {
            colonne: st.session_state.get(CLE_FILTRE.format(colonne), [])
            for colonne in COLONNES_FILTRABLES
        }
    )


def rappel_filtres(filtres: Filtres) -> None:
    """Rappelle les filtres actifs sous le titre de la page."""
    if not filtres.actifs:
        return
    morceaux = [
        f"{LIBELLES[colonne]} : {', '.join(valeurs)}"
        for colonne, valeurs in filtres.selections
    ]
    st.info("Filtres actifs : " + " · ".join(morceaux), icon=":material/filter_alt:")


def tableau_exportable(
    tableau: pd.DataFrame, nom_fichier: str, replie: bool = True
) -> None:
    """Tableau avec export CSV, replié par défaut sous le graphique."""
    conteneur = (
        st.expander("Voir les données du graphique") if replie else st.container()
    )
    with conteneur:
        st.dataframe(tableau, hide_index=True, width="stretch")
        st.download_button(
            "Télécharger en CSV",
            tableau.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"),
            file_name=nom_fichier,
            mime="text/csv",
            icon=":material/download:",
        )


def nombre_fr(valeur: float, decimales: int = 1) -> str:
    """Formate un nombre à la française : ``12,3`` ou ``457 670``."""
    texte = f"{valeur:,.{decimales}f}"
    return texte.replace(",", " ").replace(".", ",")


def mise_en_forme(
    tableau: pd.DataFrame, renommage: dict[str, str], arrondi: int = 1
) -> pd.DataFrame:
    """Arrondit et renomme les colonnes d'un agrégat pour l'affichage."""
    return tableau.round(arrondi).rename(
        columns={"effectif": "Répondants", "fiable": "Fiable", **renommage}
    )
