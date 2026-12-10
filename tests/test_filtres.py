"""Tests des filtres globaux."""

import pandas as pd
import pytest

from brfss.filtres import Filtres


@pytest.fixture
def donnees():
    return pd.DataFrame(
        {
            "sexe": ["Homme", "Femme", "Femme"],
            "etat": ["CA", "CA", "NY"],
        }
    )


def test_sans_filtre_garde_tout(donnees):
    filtres = Filtres.depuis_dict({"sexe": [], "etat": []})
    assert not filtres.actifs
    assert len(filtres.appliquer(donnees)) == 3


def test_filtres_combines(donnees):
    filtres = Filtres.depuis_dict({"sexe": ["Femme"], "etat": ["CA"]})
    resultat = filtres.appliquer(donnees)
    assert resultat.index.tolist() == [1]


def test_plusieurs_valeurs(donnees):
    filtres = Filtres.depuis_dict({"etat": ["CA", "NY"]})
    assert len(filtres.appliquer(donnees)) == 3


def test_hachable_pour_le_cache():
    a = Filtres.depuis_dict({"sexe": ["Femme"], "etat": ["CA"]})
    b = Filtres.depuis_dict({"etat": ["CA"], "sexe": ["Femme"]})
    assert a == b
    assert hash(a) == hash(b)
