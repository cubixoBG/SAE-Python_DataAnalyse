"""Chargement des données et calculs, mis en cache par Streamlit.

Le Parquet est lu une seule fois par processus (``st.cache_data``). Les
agrégats sont aussi mis en cache, par combinaison de filtres et de variables :
changer de page ou revenir à un choix précédent ne relance pas le calcul.
"""

from pathlib import Path

import pandas as pd
import streamlit as st

from brfss.agregation import AgregateurPondere
from brfss.analyse import Ecart, plus_grands_ecarts
from brfss.filtres import Filtres
from brfss.variables import COLONNES_MODULE

CHEMIN_DONNEES = (
    Path(__file__).resolve().parent.parent / "data" / "brfss2024_sante_mentale.parquet"
)


@st.cache_data(show_spinner="Chargement des données…")
def charger_donnees() -> pd.DataFrame:
    """Lit le Parquet préparé.

    Raises:
        FileNotFoundError: Le Parquet n'a pas été généré.
    """
    return pd.read_parquet(CHEMIN_DONNEES)


def donnees_ou_arret() -> pd.DataFrame:
    """Renvoie les données, ou affiche une erreur et arrête la page."""
    try:
        return charger_donnees()
    except FileNotFoundError:
        st.error(
            "Les données préparées sont introuvables "
            f"(`{CHEMIN_DONNEES.name}`). Lancer `python scripts/prepare_data.py`."
        )
        st.stop()


def _agregateur(filtres: Filtres) -> AgregateurPondere:
    """Agrégateur sur les données filtrées."""
    return AgregateurPondere(filtres.appliquer(charger_donnees()))


@st.cache_data(show_spinner=False)
def repartition(filtres: Filtres, colonne: str, facteur: str | None) -> pd.DataFrame:
    """Répartition pondérée de ``colonne``, mise en cache."""
    return _agregateur(filtres).repartition(colonne, facteur)


@st.cache_data(show_spinner=False)
def part(
    filtres: Filtres, colonne: str, modalites: tuple[str, ...], facteur: str | None
) -> pd.DataFrame:
    """Part pondérée des ``modalites`` de ``colonne``, mise en cache."""
    return _agregateur(filtres).part(colonne, modalites, facteur)


@st.cache_data(show_spinner=False)
def etats_module() -> list[str]:
    """États (abréviations) où au moins un répondant a répondu au module."""
    donnees = charger_donnees()
    a_repondu = donnees[list(COLONNES_MODULE)].notna().any(axis=1)
    return sorted(donnees.loc[a_repondu, "etat"].astype(str).unique())


@st.cache_data(show_spinner=False)
def moyenne(filtres: Filtres, colonne: str, facteur: str | None) -> pd.DataFrame:
    """Moyenne pondérée de ``colonne``, mise en cache."""
    return _agregateur(filtres).moyenne(colonne, facteur)


@st.cache_data(show_spinner=False)
def ecarts(
    filtres: Filtres,
    colonne: str,
    modalites: tuple[str, ...],
    facteurs: tuple[str, ...],
) -> list[Ecart]:
    """Plus grands écarts de ``colonne`` entre groupes, mis en cache."""
    return plus_grands_ecarts(_agregateur(filtres), colonne, modalites, facteurs)
