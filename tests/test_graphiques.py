"""Tests de la fabrique de graphiques : les figures se construisent et
respectent les règles de couleur."""

import pandas as pd

from brfss.graphiques import FabriqueGraphiques
from brfss.indicateurs import INDICATEURS

SOLITUDE = INDICATEURS["solitude"]
MODALITES = ["Toujours", "Habituellement", "Parfois", "Rarement", "Jamais"]


def test_carte():
    valeurs = pd.DataFrame(
        {"etat": ["CA", "NY"], "pourcentage": [7.2, 9.8], "effectif": [500, 800]}
    )
    figure = FabriqueGraphiques().carte(valeurs, "pourcentage", "% des adultes")
    assert list(figure.data[0].locations) == ["CA", "NY"]


def test_couleur_suit_la_modalite_meme_si_une_manque():
    # « Habituellement » absent : « Parfois » doit garder sa propre couleur.
    valeurs = pd.DataFrame(
        {
            "solitude": ["Toujours", "Parfois", "Jamais"],
            "pourcentage": [10.0, 40.0, 50.0],
            "effectif": [10, 40, 50],
        }
    )
    figure = FabriqueGraphiques().repartition(valeurs, SOLITUDE, MODALITES, None)
    couleurs = {trace.name: trace.marker.color for trace in figure.data}
    attendu = dict(zip(MODALITES, SOLITUDE.couleurs, strict=True))
    for modalite, couleur in couleurs.items():
        assert couleur == attendu[modalite]


def test_barres():
    valeurs = pd.DataFrame(
        {"sexe": ["Homme", "Femme"], "moyenne": [4.2, 5.6], "effectif": [10, 12]}
    )
    figure = FabriqueGraphiques().barres(valeurs, "moyenne", "sexe", "Jours")
    assert list(figure.data[0].x) == [4.2, 5.6]
