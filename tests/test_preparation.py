"""Tests du nettoyage des données BRFSS, sur un petit jeu fabriqué à la main."""

import math

import pandas as pd
import pytest

from brfss.preparation import (
    ColonnesManquantesError,
    DonneesInvalidesError,
    FichierIntrouvableError,
    PreparateurBRFSS,
)
from brfss.variables import VARIABLES


def jeu_brut(**colonnes):
    """Trois répondants avec des codes valides ; ``colonnes`` remplace des colonnes."""
    base = {v.source: [1.0, 1.0, 1.0] for v in VARIABLES}
    base["_STATE"] = [6.0, 36.0, 48.0]
    base["_LLCPWT"] = [120.5, 80.0, 300.25]
    base["QSTVER"] = [10.0, 20.0, 21.0]
    base.update(colonnes)
    return pd.DataFrame(base)


@pytest.fixture
def preparateur():
    return PreparateurBRFSS()


def test_libelles_et_etats(preparateur):
    donnees = preparateur.nettoyer(jeu_brut())
    assert list(donnees["etat"]) == ["CA", "NY", "TX"]
    assert list(donnees["solitude"]) == ["Toujours"] * 3
    assert list(donnees["sexe"]) == ["Homme"] * 3


def test_codes_non_reponse_deviennent_manquants(preparateur):
    donnees = preparateur.nettoyer(jeu_brut(SDLONELY=[7.0, 9.0, 3.0]))
    assert donnees["solitude"].isna().tolist() == [True, True, False]
    assert donnees["solitude"].iloc[2] == "Parfois"


def test_jours_mal_etre(preparateur):
    donnees = preparateur.nettoyer(jeu_brut(MENTHLTH=[88.0, 77.0, 15.0]))
    jours = donnees["jours_mal_etre"].tolist()
    assert jours[0] == 0
    assert math.isnan(jours[1])
    assert jours[2] == 15


def test_valeur_vide_reste_manquante(preparateur):
    donnees = preparateur.nettoyer(jeu_brut(LSATISFY=[float("nan"), 2.0, 4.0]))
    assert donnees["satisfaction_vie"].isna().tolist() == [True, False, False]


def test_code_inconnu_devient_manquant(preparateur):
    donnees = preparateur.nettoyer(jeu_brut(_SEX=[1.0, 2.0, 5.0]))
    assert donnees["sexe"].tolist()[:2] == ["Homme", "Femme"]
    assert pd.isna(donnees["sexe"].iloc[2])


def test_echelles_ordonnees(preparateur):
    donnees = preparateur.nettoyer(jeu_brut())
    assert donnees["solitude"].cat.ordered
    assert donnees["revenu"].cat.ordered
    assert not donnees["emploi"].cat.ordered


def test_colonne_manquante(preparateur):
    brut = jeu_brut().drop(columns=["SDLONELY"])
    with pytest.raises(ColonnesManquantesError, match="SDLONELY"):
        preparateur.nettoyer(brut)


def test_fichier_introuvable(preparateur, tmp_path):
    with pytest.raises(FichierIntrouvableError):
        preparateur.lire(tmp_path / "absent.XPT")


def test_poids_negatif_refuse(preparateur):
    donnees = preparateur.nettoyer(jeu_brut(_LLCPWT=[1.0, -2.0, 3.0]))
    with pytest.raises(DonneesInvalidesError):
        preparateur.valider(donnees)


def test_rapport_couverture(preparateur):
    brut = jeu_brut(
        SDLONELY=[1.0, float("nan"), float("nan")],
        EMTSUPRT=[float("nan"), float("nan"), float("nan")],
        LSATISFY=[float("nan"), float("nan"), 2.0],
    )
    rapport = preparateur.rapport_couverture(preparateur.nettoyer(brut))
    assert rapport.loc["CA", "repondants_module"] == 1
    assert rapport.loc["NY", "repondants_module"] == 0
    assert rapport.loc["TX", "versions_module"] == "21"
    assert rapport.loc["NY", "versions_module"] == ""
