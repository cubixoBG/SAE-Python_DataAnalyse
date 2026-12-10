"""Tests des agrégations pondérées, sur un petit jeu fabriqué à la main."""

import math

import pandas as pd
import pytest

from brfss.agregation import AgregateurPondere, VariableInconnueError


@pytest.fixture
def donnees():
    """Quatre répondants ; la femme pèse deux fois plus que chaque homme."""
    return pd.DataFrame(
        {
            "solitude": ["Jamais", "Jamais", "Toujours", None],
            "sexe": ["Homme", "Homme", "Femme", "Femme"],
            "jours_mal_etre": [0.0, 10.0, 30.0, float("nan")],
            "poids": [1.0, 1.0, 2.0, 5.0],
        }
    )


def test_repartition_ponderee(donnees):
    resultat = AgregateurPondere(donnees, effectif_min=1).repartition("solitude")
    pourcentages = dict(zip(resultat["solitude"], resultat["pourcentage"], strict=True))
    # Sans pondération, ce serait 67 % / 33 %.
    assert pourcentages == {"Jamais": 50.0, "Toujours": 50.0}
    assert resultat["effectif"].tolist() == [2, 1]


def test_repartition_par_facteur_totalise_100_par_groupe(donnees):
    resultat = AgregateurPondere(donnees, effectif_min=1).repartition(
        "solitude", facteur="sexe"
    )
    totaux = resultat.groupby("sexe")["pourcentage"].sum()
    assert totaux.tolist() == [100.0, 100.0]


def test_manquants_ignores(donnees):
    resultat = AgregateurPondere(donnees, effectif_min=1).repartition("solitude")
    assert resultat["effectif"].sum() == 3


def test_groupe_trop_petit_non_fiable(donnees):
    resultat = AgregateurPondere(donnees, effectif_min=2).repartition(
        "solitude", facteur="sexe"
    )
    fiable = dict(zip(resultat["sexe"], resultat["fiable"], strict=True))
    assert fiable == {"Femme": False, "Homme": True}


def test_moyenne_ponderee(donnees):
    resultat = AgregateurPondere(donnees).moyenne("jours_mal_etre")
    # (0×1 + 10×1 + 30×2) / (1 + 1 + 2)
    assert resultat["moyenne"].iloc[0] == 17.5
    assert resultat["effectif"].iloc[0] == 3


def test_moyenne_par_facteur(donnees):
    resultat = AgregateurPondere(donnees).moyenne("jours_mal_etre", "sexe")
    moyennes = dict(zip(resultat["sexe"], resultat["moyenne"], strict=True))
    assert moyennes == {"Femme": 30.0, "Homme": 5.0}


def test_donnees_vides(donnees):
    vide = donnees.iloc[0:0]
    agregateur = AgregateurPondere(vide)
    assert agregateur.repartition("solitude").empty
    assert math.isnan(agregateur.moyenne("jours_mal_etre")["moyenne"].iloc[0])


def test_variable_inconnue(donnees):
    with pytest.raises(VariableInconnueError, match="revenu"):
        AgregateurPondere(donnees).repartition("revenu")


def test_part_ponderee(donnees):
    resultat = AgregateurPondere(donnees).part("solitude", ("Toujours",))
    # Toujours pèse 2 sur 4 (le répondant sans réponse est exclu).
    assert resultat["pourcentage"].iloc[0] == 50.0
    assert resultat["effectif"].iloc[0] == 3


def test_part_par_facteur(donnees):
    resultat = AgregateurPondere(donnees).part(
        "solitude", ("Toujours",), facteur="sexe"
    )
    parts = dict(zip(resultat["sexe"], resultat["pourcentage"], strict=True))
    assert parts == {"Femme": 100.0, "Homme": 0.0}
