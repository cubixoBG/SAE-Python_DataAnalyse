"""Conversion du fichier BRFSS 2024 (XPT, ~1 Go) en Parquet réduit et nettoyé.

Voir l'ADR 0002 (``Documents/ADR/0002-preparation-donnees-parquet.md``).
"""

import logging
from pathlib import Path

import pandas as pd

from brfss.variables import COLONNES_MODULE, VARIABLES, Variable

logger = logging.getLogger(__name__)


class ErreurPreparation(Exception):
    """Erreur de base de la préparation des données."""


class FichierIntrouvableError(ErreurPreparation):
    """Le fichier XPT d'entrée n'existe pas."""


class ColonnesManquantesError(ErreurPreparation):
    """Des colonnes attendues sont absentes du fichier source."""


class DonneesInvalidesError(ErreurPreparation):
    """Le résultat du nettoyage ne passe pas les contrôles."""


def _lister_versions(versions: pd.Series) -> str:
    """Liste triée des versions de questionnaire, ex. ``"10, 20, 21"``."""
    return ", ".join(str(int(v)) for v in sorted(versions.dropna().unique()))


class PreparateurBRFSS:
    """Lit le XPT, garde les variables du projet, les nettoie et écrit un Parquet.

    Args:
        variables: Variables à extraire et recoder.
        taille_lot: Nombre de lignes lues à la fois dans le XPT, pour limiter
            la mémoire utilisée.
    """

    def __init__(
        self,
        variables: tuple[Variable, ...] = VARIABLES,
        taille_lot: int = 50_000,
    ) -> None:
        self.variables = variables
        self.taille_lot = taille_lot

    @property
    def colonnes_source(self) -> list[str]:
        """Noms des colonnes à lire dans le XPT."""
        return [v.source for v in self.variables]

    def lire(self, chemin: Path) -> pd.DataFrame:
        """Lit le fichier XPT par lots en ne gardant que les colonnes utiles.

        Args:
            chemin: Chemin du fichier ``LLCP2024.XPT``.

        Returns:
            Les colonnes source, avec les codes bruts du BRFSS.

        Raises:
            FichierIntrouvableError: Le fichier n'existe pas.
            ColonnesManquantesError: Une colonne attendue est absente.
        """
        chemin = Path(chemin)
        if not chemin.is_file():
            raise FichierIntrouvableError(
                f"Fichier introuvable : {chemin}. Télécharger LLCP2024.XPT sur "
                "https://www.cdc.gov/brfss/annual_data/annual_2024.html"
            )

        lots = []
        with pd.read_sas(
            chemin, format="xport", chunksize=self.taille_lot, iterator=True
        ) as lecteur:
            for lot in lecteur:
                if not lots:
                    self._verifier_colonnes(lot.columns)
                lots.append(lot[self.colonnes_source])
                logger.info("%d lignes lues", sum(len(x) for x in lots))

        return pd.concat(lots, ignore_index=True)

    def _verifier_colonnes(self, colonnes: pd.Index) -> None:
        """Lève ``ColonnesManquantesError`` si une colonne source manque."""
        manquantes = sorted(set(self.colonnes_source) - set(colonnes))
        if manquantes:
            raise ColonnesManquantesError(
                f"Colonnes absentes du fichier source : {', '.join(manquantes)}"
            )

    def nettoyer(self, brut: pd.DataFrame) -> pd.DataFrame:
        """Recode chaque variable : non-réponses en manquants, libellés français.

        Args:
            brut: Colonnes source avec les codes du BRFSS.

        Returns:
            Un DataFrame avec une colonne par variable, nommée en français.

        Raises:
            ColonnesManquantesError: Une colonne attendue est absente.
        """
        self._verifier_colonnes(brut.columns)
        return pd.DataFrame(
            {v.nom: self._recoder(brut[v.source], v) for v in self.variables}
        )

    @staticmethod
    def _recoder(serie: pd.Series, variable: Variable) -> pd.Series:
        """Recode une colonne selon la description de sa variable."""
        valeurs = serie.astype("float64")
        if variable.manquants or variable.modalites or variable.remplacements:
            # Les codes sont des entiers stockés en flottants dans le XPT.
            valeurs = valeurs.round()
        valeurs = valeurs.where(~valeurs.isin(variable.manquants))
        if variable.remplacements:
            valeurs = valeurs.replace(variable.remplacements)

        if variable.numerique:
            if variable.plage is not None:
                hors_plage = valeurs.notna() & ~valeurs.between(*variable.plage)
                if hors_plage.any():
                    logger.warning(
                        "%s : %d valeurs hors de la plage %s mises en manquant",
                        variable.source, hors_plage.sum(), variable.plage,
                    )
                valeurs = valeurs.where(~hors_plage)
            return valeurs.rename(variable.nom)

        libelles = valeurs.map(variable.modalites)
        inconnus = valeurs.notna() & libelles.isna()
        if inconnus.any():
            logger.warning(
                "%s : %d codes inconnus mis en manquant (%s)",
                variable.source, inconnus.sum(),
                sorted(valeurs[inconnus].unique().tolist()),
            )
        return pd.Series(
            pd.Categorical(
                libelles,
                categories=list(variable.modalites.values()),
                ordered=variable.ordonnee,
            ),
            index=serie.index,
            name=variable.nom,
        )

    @staticmethod
    def valider(donnees: pd.DataFrame) -> None:
        """Contrôle le résultat du nettoyage.

        Raises:
            DonneesInvalidesError: Données vides, poids absents ou négatifs.
        """
        if donnees.empty:
            raise DonneesInvalidesError("Aucune ligne après le nettoyage.")
        poids = donnees["poids"]
        if poids.isna().any() or (poids <= 0).any():
            raise DonneesInvalidesError(
                "Le poids _LLCPWT doit être présent et positif pour chaque "
                "répondant."
            )
        if donnees["etat"].isna().any():
            raise DonneesInvalidesError(
                "Certains répondants n'ont pas d'État reconnu."
            )

    @staticmethod
    def rapport_couverture(donnees: pd.DataFrame) -> pd.DataFrame:
        """Mesure, par État, combien de répondants ont répondu au module.

        Sert à savoir quels États ont posé le module Social Determinants, et
        dans quelles versions du questionnaire (voir l'ADR 0003).

        Returns:
            Une ligne par État : répondants, répondants au module, part du
            module, versions du questionnaire où le module a été posé.
        """
        a_repondu = donnees[list(COLONNES_MODULE)].notna().any(axis=1)
        par_etat = donnees.groupby("etat", observed=True)
        rapport = pd.DataFrame(
            {
                "repondants": par_etat.size(),
                "repondants_module": a_repondu.groupby(
                    donnees["etat"], observed=True
                ).sum(),
            }
        )
        rapport["part_module"] = (
            rapport["repondants_module"] / rapport["repondants"]
        ).round(3)
        rapport["versions_module"] = (
            donnees[a_repondu]
            .groupby("etat", observed=True)["version_questionnaire"]
            .agg(_lister_versions)
        )
        return rapport.fillna({"versions_module": ""}).sort_values(
            "part_module", ascending=False
        )

    def executer(self, entree: Path, sortie: Path) -> pd.DataFrame:
        """Enchaîne lecture, nettoyage, validation et écriture du Parquet.

        Le rapport de couverture du module est écrit à côté du Parquet
        (``rapport_couverture_module.csv``).

        Args:
            entree: Chemin du fichier XPT.
            sortie: Chemin du fichier Parquet à écrire.

        Returns:
            Les données nettoyées.
        """
        brut = self.lire(entree)
        donnees = self.nettoyer(brut)
        self.valider(donnees)

        sortie = Path(sortie)
        sortie.parent.mkdir(parents=True, exist_ok=True)
        donnees.to_parquet(sortie, index=False, compression="zstd")
        logger.info(
            "%d lignes écrites dans %s (%.1f Mo)",
            len(donnees), sortie, sortie.stat().st_size / 1e6,
        )

        rapport = self.rapport_couverture(donnees)
        chemin_rapport = sortie.parent / "rapport_couverture_module.csv"
        rapport.to_csv(chemin_rapport)
        logger.info(
            "Module Social Determinants posé dans %d États sur %d (rapport : %s)",
            (rapport["repondants_module"] > 0).sum(), len(rapport), chemin_rapport,
        )
        return donnees
