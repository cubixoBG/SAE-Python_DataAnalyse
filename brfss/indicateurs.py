"""Indicateurs de santé mentale affichés par l'application, et leurs couleurs.

Les échelles de réponse sont ordonnées d'un pôle à l'autre : elles prennent
une palette divergente (bleu = situation favorable, gris neutre au milieu,
rouge = situation défavorable), lisible par les daltoniens grâce à l'écart
de luminosité entre les marches. Voir l'ADR 0004.
"""

from dataclasses import dataclass

BLEU_FONCE = "#1b64be"
BLEU_CLAIR = "#84b9f3"
GRIS_NEUTRE = "#d9d9d9"
ROUGE_CLAIR = "#f5a3a3"
ROUGE_FONCE = "#c42f30"

BLEU_SERIE = "#257de0"
"""Couleur d'une série unique (barres de moyennes, de parts)."""

SEQUENTIEL = ["#cce3fd", "#84b9f3", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
"""Rampe bleue, du clair (faible) au foncé (élevé), pour la carte."""

GRIS_SANS_DONNEES = "#efefef"
"""Fond des États sans données sur la carte."""


@dataclass(frozen=True)
class Indicateur:
    """Un indicateur de santé mentale et sa lecture.

    Attributes:
        colonne: Colonne catégorielle du Parquet.
        titre: Titre court, pour les menus.
        cible: Modalités défavorables, comptées dans le pourcentage résumé.
        libelle_cible: Lecture du pourcentage résumé (« … % des adultes … »).
        couleurs: Une couleur par modalité, dans l'ordre des modalités.
        module: Vrai si l'indicateur vient du module optionnel Social
            Determinants, posé dans 33 États seulement.
    """

    colonne: str
    titre: str
    cible: tuple[str, ...]
    libelle_cible: str
    couleurs: tuple[str, ...]
    module: bool = False


INDICATEURS: dict[str, Indicateur] = {
    i.colonne: i
    for i in (
        Indicateur(
            "solitude",
            "Solitude",
            ("Toujours", "Habituellement"),
            "se sentent seuls souvent (toujours ou habituellement)",
            (ROUGE_FONCE, ROUGE_CLAIR, GRIS_NEUTRE, BLEU_CLAIR, BLEU_FONCE),
            module=True,
        ),
        Indicateur(
            "soutien_emotionnel",
            "Soutien émotionnel",
            ("Rarement", "Jamais"),
            "reçoivent rarement ou jamais le soutien dont ils ont besoin",
            (BLEU_FONCE, BLEU_CLAIR, GRIS_NEUTRE, ROUGE_CLAIR, ROUGE_FONCE),
            module=True,
        ),
        Indicateur(
            "satisfaction_vie",
            "Satisfaction de vie",
            ("Insatisfait", "Très insatisfait"),
            "sont insatisfaits de leur vie",
            (BLEU_FONCE, BLEU_CLAIR, ROUGE_CLAIR, ROUGE_FONCE),
            module=True,
        ),
        Indicateur(
            "mal_etre_categorie",
            "Mal-être fréquent",
            ("14 jours ou plus",),
            "ont eu 14 jours ou plus de mauvaise santé mentale dans le mois",
            (BLEU_FONCE, GRIS_NEUTRE, ROUGE_FONCE),
        ),
    )
}

FACTEURS = (
    "age_groupe",
    "sexe",
    "revenu",
    "education",
    "emploi",
    "situation_familiale",
    "milieu",
    "couverture_sante",
    "medecin_attitre",
    "renoncement_soins_cout",
    "dernier_bilan",
)
"""Variables de croisement : socio-démographie, puis accès aux soins."""
