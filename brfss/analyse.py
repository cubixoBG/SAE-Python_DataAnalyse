"""Repérage automatique des écarts les plus marqués entre groupes."""

from dataclasses import dataclass

from brfss.agregation import AgregateurPondere


@dataclass(frozen=True)
class Ecart:
    """Écart d'un indicateur entre le groupe le plus touché et le moins touché.

    Attributes:
        facteur: Colonne de croisement (ex. ``"revenu"``).
        groupe_haut: Modalité où la part est la plus élevée.
        valeur_haut: Part pondérée (%) dans ce groupe.
        groupe_bas: Modalité où la part est la plus faible.
        valeur_bas: Part pondérée (%) dans ce groupe.
    """

    facteur: str
    groupe_haut: str
    valeur_haut: float
    groupe_bas: str
    valeur_bas: float

    @property
    def rapport(self) -> float:
        """Combien de fois la part est plus élevée dans le groupe le plus touché."""
        return self.valeur_haut / self.valeur_bas


def plus_grands_ecarts(
    agregateur: AgregateurPondere,
    colonne: str,
    modalites: tuple[str, ...],
    facteurs: tuple[str, ...],
    nombre: int = 3,
) -> list[Ecart]:
    """Classe les facteurs selon l'écart qu'ils produisent sur un indicateur.

    Seuls les groupes fiables (effectif suffisant) et de part non nulle sont
    comparés.

    Args:
        agregateur: Agrégateur sur les données (filtrées ou non).
        colonne: Indicateur étudié (ex. ``"solitude"``).
        modalites: Modalités comptées dans la part (ex. ``("Toujours",)``).
        facteurs: Facteurs à comparer.
        nombre: Nombre d'écarts renvoyés.

    Returns:
        Les ``nombre`` plus grands écarts, du plus grand au plus petit.
    """
    ecarts = []
    for facteur in facteurs:
        parts = agregateur.part(colonne, modalites, facteur)
        parts = parts[parts["fiable"] & (parts["pourcentage"] > 0)]
        if len(parts) < 2:
            continue
        haut = parts.loc[parts["pourcentage"].idxmax()]
        bas = parts.loc[parts["pourcentage"].idxmin()]
        ecarts.append(
            Ecart(
                facteur,
                str(haut[facteur]),
                float(haut["pourcentage"]),
                str(bas[facteur]),
                float(bas["pourcentage"]),
            )
        )
    return sorted(ecarts, key=lambda e: e.rapport, reverse=True)[:nombre]
