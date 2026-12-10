"""Tests de bout en bout : l'application tourne sans erreur sur les vraies
données (Parquet du dépôt), sur chaque page, avec et sans filtres."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from brfss.indicateurs import FACTEURS, INDICATEURS

RACINE = Path(__file__).resolve().parent.parent
PAGES = ["vues/accueil.py", "vues/carte.py", "vues/croiseur.py", "vues/methodologie.py"]


def lancer(page: str, **etat) -> AppTest:
    """Lance l'application depuis ``app.py`` puis ouvre ``page``."""
    app = AppTest.from_file(str(RACINE / "app.py"), default_timeout=60)
    for cle, valeur in etat.items():
        app.session_state[cle] = valeur
    app.run()
    return app.switch_page(page).run()


@pytest.mark.parametrize("page", PAGES)
def test_page_sans_erreur(page):
    app = lancer(page)
    assert not app.exception, app.exception


@pytest.mark.parametrize("page", PAGES)
def test_page_avec_filtres(page):
    app = lancer(page, filtre_sexe=["Femme"], filtre_etat=["CA", "TX"])
    assert not app.exception, app.exception


def test_filtre_sans_repondant():
    app = lancer("vues/croiseur.py", filtre_etat=["GU"], filtre_age_groupe=["18-24"])
    assert not app.exception, app.exception


@pytest.mark.parametrize(
    "page, cle",
    [
        ("vues/carte.py", "carte_indicateur"),
        ("vues/croiseur.py", "croiseur_indicateur"),
    ],
)
def test_tous_les_indicateurs(page, cle):
    for indicateur in [*INDICATEURS, "jours_mal_etre"]:
        app = lancer(page, **{cle: indicateur})
        assert not app.exception, (indicateur, app.exception)


@pytest.mark.parametrize("facteur", FACTEURS)
def test_croiseur_tous_les_facteurs(facteur):
    app = lancer("vues/croiseur.py", croiseur_facteur=facteur)
    assert not app.exception, (facteur, app.exception)
