"""Dictionnaire des variables BRFSS 2024 retenues pour le projet.

Chaque variable source du fichier XPT est décrite par un objet ``Variable`` :
nom de colonne en sortie, codes de non-réponse, libellés français des
modalités. Les codes proviennent du codebook officiel
(``Documents/dataset_brfss2024/codebook24_llcp-v2-508``).
"""

from dataclasses import dataclass, field

FREQUENCE = {
    1: "Toujours",
    2: "Habituellement",
    3: "Parfois",
    4: "Rarement",
    5: "Jamais",
}

ETATS = {
    1: ("AL", "Alabama"), 2: ("AK", "Alaska"), 4: ("AZ", "Arizona"),
    5: ("AR", "Arkansas"), 6: ("CA", "California"), 8: ("CO", "Colorado"),
    9: ("CT", "Connecticut"), 10: ("DE", "Delaware"),
    11: ("DC", "District of Columbia"), 12: ("FL", "Florida"),
    13: ("GA", "Georgia"), 15: ("HI", "Hawaii"), 16: ("ID", "Idaho"),
    17: ("IL", "Illinois"), 18: ("IN", "Indiana"), 19: ("IA", "Iowa"),
    20: ("KS", "Kansas"), 21: ("KY", "Kentucky"), 22: ("LA", "Louisiana"),
    23: ("ME", "Maine"), 24: ("MD", "Maryland"), 25: ("MA", "Massachusetts"),
    26: ("MI", "Michigan"), 27: ("MN", "Minnesota"), 28: ("MS", "Mississippi"),
    29: ("MO", "Missouri"), 30: ("MT", "Montana"), 31: ("NE", "Nebraska"),
    32: ("NV", "Nevada"), 33: ("NH", "New Hampshire"), 34: ("NJ", "New Jersey"),
    35: ("NM", "New Mexico"), 36: ("NY", "New York"),
    37: ("NC", "North Carolina"), 38: ("ND", "North Dakota"), 39: ("OH", "Ohio"),
    40: ("OK", "Oklahoma"), 41: ("OR", "Oregon"), 42: ("PA", "Pennsylvania"),
    44: ("RI", "Rhode Island"), 45: ("SC", "South Carolina"),
    46: ("SD", "South Dakota"), 47: ("TN", "Tennessee"), 48: ("TX", "Texas"),
    49: ("UT", "Utah"), 50: ("VT", "Vermont"), 51: ("VA", "Virginia"),
    53: ("WA", "Washington"), 54: ("WV", "West Virginia"),
    55: ("WI", "Wisconsin"), 56: ("WY", "Wyoming"), 66: ("GU", "Guam"),
    72: ("PR", "Puerto Rico"), 78: ("VI", "U.S. Virgin Islands"),
}
"""Code FIPS de ``_STATE`` -> (abréviation postale, nom)."""

NOMS_ETATS = {abrev: nom for abrev, nom in ETATS.values()}
"""Abréviation postale -> nom de l'État, pour l'affichage."""


@dataclass(frozen=True)
class Variable:
    """Description d'une variable source et de son recodage.

    Attributes:
        source: Nom de la colonne dans le fichier XPT.
        nom: Nom de la colonne dans le Parquet de sortie.
        libelle: Libellé français, pour l'interface.
        modalites: Code -> libellé français. Vide pour une variable numérique.
        manquants: Codes à transformer en valeur manquante
            (« ne sait pas », « refus »…).
        ordonnee: Vrai si les modalités suivent un ordre (échelle, tranches).
        remplacements: Codes à remplacer avant le recodage (ex. 88 -> 0).
        plage: Bornes (min, max) admises pour une variable numérique.
    """

    source: str
    nom: str
    libelle: str
    modalites: dict[int, str] = field(default_factory=dict)
    manquants: frozenset[int] = frozenset()
    ordonnee: bool = False
    remplacements: dict[int, int] = field(default_factory=dict)
    plage: tuple[float, float] | None = None

    @property
    def numerique(self) -> bool:
        """Vrai si la variable reste numérique (pas de modalités)."""
        return not self.modalites


VARIABLES: tuple[Variable, ...] = (
    # --- Identification et pondération ---
    Variable(
        "_STATE", "etat", "État",
        modalites={fips: abrev for fips, (abrev, _) in ETATS.items()},
    ),
    Variable("QSTVER", "version_questionnaire", "Version du questionnaire"),
    Variable("_LLCPWT", "poids", "Poids final du répondant"),
    # --- Santé mentale et lien social (module Social Determinants) ---
    Variable(
        "SDLONELY", "solitude", "Fréquence du sentiment de solitude",
        modalites=FREQUENCE, manquants=frozenset({7, 9}), ordonnee=True,
    ),
    Variable(
        "EMTSUPRT", "soutien_emotionnel",
        "Fréquence du soutien social et émotionnel reçu",
        modalites=FREQUENCE, manquants=frozenset({7, 9}), ordonnee=True,
    ),
    Variable(
        "LSATISFY", "satisfaction_vie", "Satisfaction de vie",
        modalites={
            1: "Très satisfait",
            2: "Satisfait",
            3: "Insatisfait",
            4: "Très insatisfait",
        },
        manquants=frozenset({7, 9}), ordonnee=True,
    ),
    # --- Santé mentale (questions posées dans tous les États) ---
    Variable(
        "MENTHLTH", "jours_mal_etre",
        "Jours de mauvaise santé mentale sur les 30 derniers",
        manquants=frozenset({77, 99}), remplacements={88: 0}, plage=(0, 30),
    ),
    Variable(
        "_MENT14D", "mal_etre_categorie",
        "Jours de mauvaise santé mentale (catégories)",
        modalites={1: "0 jour", 2: "1 à 13 jours", 3: "14 jours ou plus"},
        manquants=frozenset({9}), ordonnee=True,
    ),
    # --- Socio-démographie ---
    Variable(
        "_AGEG5YR", "age_5ans", "Âge (tranches de 5 ans)",
        modalites={
            1: "18-24", 2: "25-29", 3: "30-34", 4: "35-39", 5: "40-44",
            6: "45-49", 7: "50-54", 8: "55-59", 9: "60-64", 10: "65-69",
            11: "70-74", 12: "75-79", 13: "80 et plus",
        },
        manquants=frozenset({14}), ordonnee=True,
    ),
    Variable(
        "_AGE_G", "age_groupe", "Âge (6 groupes)",
        modalites={
            1: "18-24", 2: "25-34", 3: "35-44", 4: "45-54", 5: "55-64",
            6: "65 et plus",
        },
        ordonnee=True,
    ),
    Variable("_SEX", "sexe", "Sexe", modalites={1: "Homme", 2: "Femme"}),
    Variable(
        "_INCOMG1", "revenu", "Revenu annuel du foyer",
        modalites={
            1: "Moins de 15 000 $",
            2: "15 000 à 25 000 $",
            3: "25 000 à 35 000 $",
            4: "35 000 à 50 000 $",
            5: "50 000 à 100 000 $",
            6: "100 000 à 200 000 $",
            7: "200 000 $ et plus",
        },
        manquants=frozenset({9}), ordonnee=True,
    ),
    Variable(
        "_EDUCAG", "education", "Niveau d'éducation",
        modalites={
            1: "Sans diplôme du secondaire",
            2: "Diplôme du secondaire",
            3: "Études supérieures non terminées",
            4: "Diplôme d'études supérieures",
        },
        manquants=frozenset({9}), ordonnee=True,
    ),
    Variable(
        "EMPLOY1", "emploi", "Situation professionnelle",
        modalites={
            1: "Salarié",
            2: "Indépendant",
            3: "Sans emploi depuis 1 an ou plus",
            4: "Sans emploi depuis moins d'un an",
            5: "Au foyer",
            6: "Étudiant",
            7: "Retraité",
            8: "Dans l'incapacité de travailler",
        },
        manquants=frozenset({9}),
    ),
    Variable(
        "MARITAL", "situation_familiale", "Situation familiale",
        modalites={
            1: "Marié",
            2: "Divorcé",
            3: "Veuf",
            4: "Séparé",
            5: "Jamais marié",
            6: "En couple non marié",
        },
        manquants=frozenset({9}),
    ),
    Variable(
        "_URBSTAT", "milieu", "Milieu de vie",
        modalites={1: "Urbain", 2: "Rural"},
    ),
    # --- Accès aux soins ---
    Variable(
        "_HLTHPL2", "couverture_sante", "Couverture santé",
        modalites={1: "Assuré", 2: "Non assuré"},
        manquants=frozenset({9}),
    ),
    Variable(
        "PERSDOC3", "medecin_attitre", "Médecin attitré",
        modalites={1: "Un seul", 2: "Plusieurs", 3: "Aucun"},
        manquants=frozenset({7, 9}),
    ),
    Variable(
        "MEDCOST1", "renoncement_soins_cout",
        "A renoncé à consulter à cause du coût (12 derniers mois)",
        modalites={1: "Oui", 2: "Non"},
        manquants=frozenset({7, 9}),
    ),
    Variable(
        "CHECKUP1", "dernier_bilan", "Dernier bilan de santé",
        modalites={
            1: "Moins d'un an",
            2: "1 à 2 ans",
            3: "2 à 5 ans",
            4: "5 ans ou plus",
            8: "Jamais",
        },
        manquants=frozenset({7, 9}), ordonnee=True,
    ),
)

COLONNES_MODULE = ("solitude", "soutien_emotionnel", "satisfaction_vie")
"""Colonnes issues du module optionnel Social Determinants."""

LIBELLES = {v.nom: v.libelle for v in VARIABLES}
"""Nom de colonne -> libellé français."""
