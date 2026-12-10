"""Feuille de style et composants visuels de l'application.

Style « service infographie d'un quotidien » : filets fins, aucun dégradé ni
ombre, le texte en une seule couleur. Le CSS ne connaît pas le thème actif :
filets et textes secondaires sont dérivés de ``currentColor`` (la couleur du
texte du thème) par transparence, ce qui marche en sombre comme en clair.
"""

from dataclasses import dataclass
from html import escape

import streamlit as st

CSS = """
:root {
  --rouge: #e0464a;
  --gris: #8b8b8b;
  --voile: color-mix(in srgb, currentColor 6%, transparent);
  --trait: color-mix(in srgb, currentColor 16%, transparent);
  --discret: color-mix(in srgb, currentColor 68%, transparent);
}

/* Largeur de lecture confortable sur grand écran. */
.block-container { max-width: 1240px; padding-top: 4.6rem; }
[data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li { max-width: 78ch; }

/* --- En-tête de page : titre qui dit le constat, chapeau --- */
.entete { margin: .4rem 0 1.8rem; padding-bottom: 1.2rem; border-bottom: 1px solid var(--trait); }
.entete h1 {
  font: 700 clamp(2rem, 3.2vw, 2.9rem)/1.05 "Red Hat Display", sans-serif;
  letter-spacing: -0.01em; margin: 0 0 .7rem; padding: 0; max-width: 22ch;
}
.entete p { font-size: 1.06rem; line-height: 1.55; color: var(--discret); max-width: 64ch; margin: 0; }

/* --- Titres de section, sous un filet --- */
.section { margin: 2.2rem 0 1rem; padding-top: .8rem; border-top: 2px solid currentColor; }
.section h2 {
  font: 700 1.35rem/1.2 "Red Hat Display", sans-serif; margin: 0; padding: 0;
  letter-spacing: -0.01em;
}
.section p { margin: .3rem 0 0; color: var(--discret); font-size: .95rem; }

/* --- Chiffres clés : une rangée séparée par des filets verticaux --- */
.chiffres {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  border-top: 1px solid var(--trait); border-bottom: 1px solid var(--trait);
}
.chiffre { padding: 1rem 1.2rem 1.1rem; border-left: 1px solid var(--trait); }
.chiffre:first-child { border-left: 0; padding-left: 0; }
.chiffre__titre { font: 600 .95rem/1.25 "Red Hat Text", sans-serif; }
.chiffre__valeur {
  font: 700 2.6rem/1 "Red Hat Display", sans-serif; letter-spacing: -0.02em;
  margin: .6rem 0 .45rem; font-variant-numeric: tabular-nums; white-space: nowrap;
}
.chiffre__valeur small { font-size: 1.05rem; font-weight: 600; margin-left: .1rem; }
.chiffre__legende { font-size: .88rem; line-height: 1.45; color: var(--discret); }
.chiffre__portee { font-size: .8rem; margin-top: .5rem; color: var(--discret); }
.alerte { font-size: .8rem; margin-top: .4rem; color: #f2a65a; }

/* --- Écarts : deux barres sur une échelle commune --- */
.ecarts { display: grid; gap: 1.6rem 2.4rem; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); }
.ecart { border-top: 1px solid var(--trait); padding-top: .9rem; }
.ecart__facteur { font: 600 .95rem/1.3 "Red Hat Text", sans-serif; }
.ecart__rapport {
  font: 700 2.4rem/1 "Red Hat Display", sans-serif; letter-spacing: -0.02em;
  margin: .5rem 0 .35rem;
}
.ecart__phrase { font-size: .9rem; line-height: 1.45; color: var(--discret); margin-bottom: .8rem; }
.barre { display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: .2rem .8rem; align-items: center; margin-top: .55rem; }
.barre__nom { font-size: .88rem; grid-column: 1 / -1; }
.barre__piste { height: 10px; }
.barre__piste span { display: block; height: 100%; border-radius: 0 2px 2px 0; }
.barre__val { font: 600 .92rem "Red Hat Text", sans-serif; font-variant-numeric: tabular-nums; white-space: nowrap; }

/* --- Classement --- */
.classement__titre { font: 600 .95rem/1.3 "Red Hat Text", sans-serif; margin-bottom: .4rem; }
.classement { list-style: none; padding: 0; margin: 0; border-top: 1px solid var(--trait); }
.classement li {
  display: grid; grid-template-columns: 1.6rem minmax(0, 1fr) auto; gap: .6rem; align-items: baseline;
  padding: .55rem 0; border-bottom: 1px solid var(--trait); font-size: .95rem;
}
.classement .rang { color: var(--discret); font-variant-numeric: tabular-nums; }
.classement .val { font-weight: 600; font-variant-numeric: tabular-nums; white-space: nowrap; }

/* --- Liens vers les pages : simples rangées sous un filet --- */
[data-testid="stPageLink"] a { border-top: 1px solid var(--trait); border-radius: 0; padding: .7rem 0; }
[data-testid="stPageLink"] a:hover { background: var(--voile); }
[data-testid="stPageLink"] p { font-weight: 600; }
"""


def injecter_css() -> None:
    """Ajoute la feuille de style à la page."""
    st.html(f"<style>{CSS}</style>")


def entete(titre: str, description: str = "") -> None:
    """En-tête de page : un titre qui dit le constat, puis un chapeau."""
    paragraphe = f"<p>{escape(description)}</p>" if description else ""
    st.html(f'<header class="entete"><h1>{escape(titre)}</h1>{paragraphe}</header>')


def section(titre: str, sous_titre: str = "") -> None:
    """Titre de section avec une phrase d'explication optionnelle."""
    texte = f"<p>{escape(sous_titre)}</p>" if sous_titre else ""
    st.html(f'<div class="section"><h2>{escape(titre)}</h2>{texte}</div>')


@dataclass(frozen=True)
class CarteChiffre:
    """Un chiffre clé.

    Attributes:
        titre: Nom de l'indicateur.
        valeur: Valeur formatée (sans unité).
        unite: Unité affichée en petit après la valeur.
        legende: Phrase de lecture sous la valeur.
        portee: Champ couvert (ex. « 33 États »).
        alerte: Avertissement (ex. effectif faible).
    """

    titre: str
    valeur: str
    unite: str
    legende: str
    portee: str = ""
    alerte: str = ""


def cartes_chiffres(cartes: list[CarteChiffre]) -> None:
    """Rangée de chiffres clés séparés par des filets."""
    blocs = []
    for carte in cartes:
        portee = (
            f'<div class="chiffre__portee">{escape(carte.portee)}</div>'
            if carte.portee
            else ""
        )
        alerte = (
            f'<div class="alerte" role="note">{escape(carte.alerte)}</div>'
            if carte.alerte
            else ""
        )
        blocs.append(
            f'<article class="chiffre" aria-label="{escape(carte.titre)}">'
            f'<div class="chiffre__titre">{escape(carte.titre)}</div>'
            f'<div class="chiffre__valeur">{escape(carte.valeur)}'
            f"<small>{escape(carte.unite)}</small></div>"
            f'<div class="chiffre__legende">{escape(carte.legende)}</div>'
            f"{portee}{alerte}</article>"
        )
    st.html(f'<div class="chiffres">{"".join(blocs)}</div>')


@dataclass(frozen=True)
class CarteEcart:
    """Écart entre deux groupes, en pourcentages."""

    facteur: str
    rapport: str
    phrase: str
    groupe_haut: str
    valeur_haut: float
    groupe_bas: str
    valeur_bas: float


def _barre(nom: str, valeur: float, echelle: float, couleur: str) -> str:
    """Une barre horizontale : nom au-dessus, longueur, valeur à droite."""
    largeur = valeur / echelle * 100 if echelle else 0
    texte = f"{valeur:.1f}".replace(".", ",")
    return (
        f'<div class="barre"><span class="barre__nom">{escape(nom)}</span>'
        f'<div class="barre__piste"><span style="width:{largeur:.1f}%;'
        f'background:{couleur}"></span></div>'
        f'<span class="barre__val">{texte} %</span></div>'
    )


def cartes_ecarts(cartes: list[CarteEcart]) -> None:
    """Écarts entre groupes, barres dessinées sur une échelle commune."""
    echelle = max(c.valeur_haut for c in cartes)
    blocs = [
        f'<article class="ecart"><div class="ecart__facteur">{escape(c.facteur)}</div>'
        f'<div class="ecart__rapport">{escape(c.rapport)}</div>'
        f'<div class="ecart__phrase">{escape(c.phrase)}</div>'
        f"{_barre(c.groupe_haut, c.valeur_haut, echelle, 'var(--rouge)')}"
        f"{_barre(c.groupe_bas, c.valeur_bas, echelle, 'var(--gris)')}</article>"
        for c in cartes
    ]
    st.html(f'<div class="ecarts">{"".join(blocs)}</div>')


def classement(lignes: list[tuple[str, str]], titre: str) -> None:
    """Liste numérotée (nom, valeur) sous un petit titre."""
    elements = "".join(
        f'<li><span class="rang">{rang}</span><span>{escape(nom)}</span>'
        f'<span class="val">{escape(valeur)}</span></li>'
        for rang, (nom, valeur) in enumerate(lignes, start=1)
    )
    st.html(
        f'<div class="classement__titre">{escape(titre)}</div>'
        f'<ol class="classement">{elements}</ol>'
    )
