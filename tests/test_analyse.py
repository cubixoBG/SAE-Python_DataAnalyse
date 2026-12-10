"""Tests du repérage des écarts entre groupes."""

import pandas as pd

from brfss.agregation import AgregateurPondere
from brfss.analyse import plus_grands_ecarts


def test_plus_grand_ecart_en_premier():
    donnees = pd.DataFrame(
        {
            # Revenu : 3 seuls sur 4 chez les bas revenus, 1 sur 4 chez les hauts.
            "revenu": ["bas"] * 4 + ["haut"] * 4,
            # Sexe : 2 seuls sur 4 de chaque côté, pas d'écart.
            "sexe": ["H", "F", "F", "H", "H", "F", "F", "H"],
            "solitude": ["Oui", "Oui", "Oui", "Non", "Oui", "Non", "Non", "Non"],
            "poids": [1.0] * 8,
        }
    )
    ecarts = plus_grands_ecarts(
        AgregateurPondere(donnees, effectif_min=1),
        "solitude",
        ("Oui",),
        ("sexe", "revenu"),
    )
    assert [e.facteur for e in ecarts] == ["revenu", "sexe"]
    assert ecarts[0].groupe_haut == "bas"
    assert ecarts[0].rapport == 3.0


def test_groupes_non_fiables_ignores():
    donnees = pd.DataFrame(
        {
            "revenu": ["bas", "haut", "haut"],
            "solitude": ["Oui", "Oui", "Non"],
            "poids": [1.0, 1.0, 1.0],
        }
    )
    ecarts = plus_grands_ecarts(
        AgregateurPondere(donnees, effectif_min=2), "solitude", ("Oui",), ("revenu",)
    )
    assert ecarts == []
