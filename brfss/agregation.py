"""Agrégations pondérées par le poids BRFSS ``_LLCPWT`` (voir l'ADR 0003).

Tous les pourcentages et moyennes affichés par l'application passent par
``AgregateurPondere``. Les effectifs bruts sont gardés à côté pour signaler
les groupes trop petits pour être fiables.
"""

import pandas as pd


class VariableInconnueError(KeyError):
    """Une colonne demandée n'existe pas dans les données."""


class AgregateurPondere:
    """Calcule des répartitions et des moyennes pondérées.

    Les lignes où la variable étudiée (ou le facteur de croisement) est
    manquante sont ignorées.

    Args:
        donnees: Données nettoyées (issues du Parquet).
        poids: Nom de la colonne de poids.
        effectif_min: Nombre minimal de répondants pour qu'un groupe soit
            jugé fiable.
    """

    def __init__(
        self,
        donnees: pd.DataFrame,
        poids: str = "poids",
        effectif_min: int = 50,
    ) -> None:
        self.donnees = donnees
        self.poids = poids
        self.effectif_min = effectif_min
        self._verifier([poids])

    def _verifier(self, colonnes: list[str]) -> None:
        """Lève ``VariableInconnueError`` si une colonne est absente."""
        absentes = [c for c in colonnes if c not in self.donnees.columns]
        if absentes:
            raise VariableInconnueError(
                f"Colonnes inconnues : {', '.join(absentes)}"
            )

    def repartition(
        self, indicateur: str, facteur: str | None = None
    ) -> pd.DataFrame:
        """Répartition pondérée (en %) des modalités d'un indicateur.

        Args:
            indicateur: Variable catégorielle étudiée (ex. ``"solitude"``).
            facteur: Variable de croisement (ex. ``"sexe"``). Si fournie, les
                pourcentages totalisent 100 dans chaque modalité du facteur.

        Returns:
            Une ligne par modalité (et par modalité du facteur), avec les
            colonnes ``effectif`` (répondants bruts), ``pourcentage`` (pondéré)
            et ``fiable`` (effectif du groupe suffisant).

        Raises:
            VariableInconnueError: Colonne absente des données.
        """
        groupes = [facteur] if facteur else []
        colonnes = [*groupes, indicateur]
        self._verifier(colonnes)
        donnees = self.donnees.dropna(subset=colonnes)

        resultat = (
            donnees.groupby(colonnes, observed=True)
            .agg(
                effectif=(self.poids, "size"),
                somme_poids=(self.poids, "sum"),
            )
            .reset_index()
        )
        if groupes:
            par_groupe = resultat.groupby(groupes, observed=True)
            total_poids = par_groupe["somme_poids"].transform("sum")
            effectif_groupe = par_groupe["effectif"].transform("sum")
        else:
            total_poids = resultat["somme_poids"].sum()
            effectif_groupe = resultat["effectif"].sum()

        resultat["pourcentage"] = 100 * resultat["somme_poids"] / total_poids
        resultat["fiable"] = effectif_groupe >= self.effectif_min
        return resultat.drop(columns="somme_poids")

    def moyenne(self, variable: str, facteur: str | None = None) -> pd.DataFrame:
        """Moyenne pondérée d'une variable numérique.

        Args:
            variable: Variable numérique (ex. ``"jours_mal_etre"``).
            facteur: Variable de croisement, optionnelle.

        Returns:
            Une ligne par modalité du facteur (ou une seule ligne), avec les
            colonnes ``moyenne``, ``effectif`` et ``fiable``.

        Raises:
            VariableInconnueError: Colonne absente des données.
        """
        groupes = [facteur] if facteur else []
        self._verifier([*groupes, variable])
        donnees = self.donnees.dropna(subset=[*groupes, variable])
        resultat = self._sommer(
            donnees, groupes, donnees[variable] * donnees[self.poids]
        )
        resultat["moyenne"] = resultat["somme"] / resultat["somme_poids"]
        resultat["fiable"] = resultat["effectif"] >= self.effectif_min
        return resultat.drop(columns=["somme", "somme_poids"])

    def part(
        self,
        colonne: str,
        modalites: tuple[str, ...],
        facteur: str | None = None,
    ) -> pd.DataFrame:
        """Part pondérée (en %) des répondants dont la réponse est dans ``modalites``.

        Exemple : la part des adultes qui se sentent seuls « Toujours » ou
        « Habituellement », par État.

        Args:
            colonne: Variable catégorielle étudiée.
            modalites: Modalités comptées au numérateur.
            facteur: Variable de croisement, optionnelle.

        Returns:
            Une ligne par modalité du facteur (ou une seule ligne), avec les
            colonnes ``pourcentage``, ``effectif`` et ``fiable``.

        Raises:
            VariableInconnueError: Colonne absente des données.
        """
        groupes = [facteur] if facteur else []
        self._verifier([*groupes, colonne])
        donnees = self.donnees.dropna(subset=[*groupes, colonne])
        poids_cible = donnees[self.poids].where(
            donnees[colonne].isin(modalites), 0.0
        )
        resultat = self._sommer(donnees, groupes, poids_cible)
        resultat["pourcentage"] = 100 * resultat["somme"] / resultat["somme_poids"]
        resultat["fiable"] = resultat["effectif"] >= self.effectif_min
        return resultat.drop(columns=["somme", "somme_poids"])

    def _sommer(
        self, donnees: pd.DataFrame, groupes: list[str], numerateur: pd.Series
    ) -> pd.DataFrame:
        """Somme ``numerateur``, les poids et les effectifs, par groupe ou au total."""
        donnees = donnees.assign(numerateur=numerateur)
        if groupes:
            return (
                donnees.groupby(groupes, observed=True)
                .agg(
                    somme=("numerateur", "sum"),
                    somme_poids=(self.poids, "sum"),
                    effectif=(self.poids, "size"),
                )
                .reset_index()
            )
        return pd.DataFrame(
            {
                "somme": [donnees["numerateur"].sum()],
                "somme_poids": [donnees[self.poids].sum()],
                "effectif": [len(donnees)],
            }
        )
