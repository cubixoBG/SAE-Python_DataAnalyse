"""Filtres globaux appliqués aux données (barre latérale de l'application)."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

import pandas as pd

COLONNES_FILTRABLES = ("etat", "age_groupe", "sexe", "revenu", "milieu")
"""Colonnes proposées dans la barre latérale."""


@dataclass(frozen=True)
class Filtres:
    """Sélections de l'utilisateur, colonne par colonne.

    La classe est immuable et hachable, ce qui permet de l'utiliser comme clé
    du cache Streamlit.

    Attributes:
        selections: Paires (colonne, valeurs gardées). Une colonne absente
            n'est pas filtrée.
    """

    selections: tuple[tuple[str, tuple[str, ...]], ...] = ()

    @classmethod
    def depuis_dict(cls, choix: Mapping[str, Sequence[str]]) -> "Filtres":
        """Construit les filtres en ignorant les colonnes sans sélection."""
        return cls(
            tuple(
                (colonne, tuple(valeurs))
                for colonne, valeurs in sorted(choix.items())
                if valeurs
            )
        )

    @property
    def actifs(self) -> bool:
        """Vrai si au moins une colonne est filtrée."""
        return bool(self.selections)

    def appliquer(self, donnees: pd.DataFrame) -> pd.DataFrame:
        """Garde les lignes qui respectent toutes les sélections.

        Raises:
            KeyError: Une colonne filtrée n'existe pas dans les données.
        """
        masque = pd.Series(True, index=donnees.index)
        for colonne, valeurs in self.selections:
            masque &= donnees[colonne].isin(valeurs)
        return donnees[masque]
