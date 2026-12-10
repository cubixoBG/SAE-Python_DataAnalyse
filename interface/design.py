"""Feuille de style et composants visuels de l'application.

Le CSS ne connaît pas le thème actif : les fonds et bordures sont dérivés de
``currentColor`` (la couleur du texte du thème) par transparence, ce qui
donne le bon rendu en clair comme en sombre. L'accent violet et le dégradé
sont lisibles sur les deux fonds : chaque couleur du dégradé dépasse 3:1
sur le fond clair (#f6f7fb) et sur le fond sombre (#0b1020).
"""

from dataclasses import dataclass
from html import escape

import streamlit as st

CSS = """
:root {
  --accent: #8b7cf6;
  --accent-2: #338ced;
  /* Chaque arrêt dépasse 3:1 sur les deux fonds (texte large). */
  --degrade: linear-gradient(100deg, #7c6cf2 0%, #3b8fea 55%, #2a8bd0 100%);
  --voile: color-mix(in srgb, currentColor 5%, transparent);
  --voile-fort: color-mix(in srgb, currentColor 9%, transparent);
  --trait: color-mix(in srgb, currentColor 13%, transparent);
  --discret: color-mix(in srgb, currentColor 66%, transparent);
}

/* Largeur de lecture confortable sur grand écran. */
.block-container { max-width: 1240px; padding-top: 5.2rem; }
/* Longueur de ligne confortable pour le texte courant. */
[data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li { max-width: 78ch; }

/* --- En-tête de page --- */
.entete { margin: 0.4rem 0 1.6rem; }
.surtitre {
  display: inline-flex; align-items: center; gap: .5rem;
  font: 600 .74rem/1 "Inter", sans-serif; letter-spacing: .12em;
  text-transform: uppercase; color: var(--discret);
  padding: .45rem .75rem; border: 1px solid var(--trait); border-radius: 999px;
  background: var(--voile);
}
.surtitre::before {
  content: ""; width: .45rem; height: .45rem; border-radius: 50%;
  background: var(--degrade); box-shadow: 0 0 10px var(--accent);
}
.entete h1 {
  font: 700 clamp(2rem, 3.4vw, 3.1rem)/1.08 "Space Grotesk", sans-serif;
  letter-spacing: -0.02em; margin: 1rem 0 .7rem; padding: 0;
}
.entete p { font-size: 1.06rem; line-height: 1.6; color: var(--discret); max-width: 62ch; }
.degrade {
  background: var(--degrade); -webkit-background-clip: text; background-clip: text;
  color: transparent;
}

/* --- Titres de section --- */
.section { margin: 1.6rem 0 1rem; }
.section h2 {
  font: 650 1.45rem/1.2 "Space Grotesk", sans-serif; margin: 0; padding: 0;
  letter-spacing: -0.01em;
}
.section p { margin: .35rem 0 0; color: var(--discret); font-size: .95rem; }

/* --- Cartes de chiffres --- */
.grille {
  display: grid; gap: 14px;
  grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
}
.kpi {
  position: relative; overflow: hidden;
  padding: 1.15rem 1.2rem 1.1rem; border-radius: 16px;
  border: 1px solid var(--trait); background: var(--voile);
  transition: transform .18s ease, border-color .18s ease, box-shadow .18s ease;
}
.kpi::after {
  content: ""; position: absolute; inset: 0 0 auto 0; height: 2px;
  background: var(--degrade); opacity: .85;
}
.kpi:hover {
  transform: translateY(-2px); border-color: color-mix(in srgb, var(--accent) 45%, transparent);
  box-shadow: 0 10px 30px -12px color-mix(in srgb, var(--accent) 55%, transparent);
}
.kpi__titre { font: 600 .84rem/1.25 "Inter", sans-serif; color: var(--discret); }
.badge {
  display: inline-block; margin-top: .75rem;
  font: 600 .68rem/1 "Inter", sans-serif; padding: .3rem .55rem; border-radius: 999px;
  border: 1px solid var(--trait); color: var(--discret); white-space: nowrap;
}
.kpi__valeur {
  font: 700 2.5rem/1 "Space Grotesk", sans-serif; letter-spacing: -0.03em;
  margin: .8rem 0 .2rem;
}
.kpi__valeur small { font-size: 1.05rem; font-weight: 600; margin-left: .15rem; }
.kpi__legende { font-size: .86rem; line-height: 1.45; color: var(--discret); min-height: 2.6em; }
.jauge {
  height: 6px; border-radius: 99px; background: var(--voile-fort); margin-top: .9rem;
  overflow: hidden;
}
.jauge span { display: block; height: 100%; border-radius: 99px; background: var(--degrade); }
.alerte { font-size: .78rem; margin-top: .55rem; color: #f2a65a; }

/* --- Cartes d'écarts --- */
.ecart {
  padding: 1.2rem 1.25rem; border-radius: 16px; border: 1px solid var(--trait);
  background:
    radial-gradient(120% 120% at 100% 0%, color-mix(in srgb, var(--accent) 14%, transparent) 0%, transparent 55%),
    var(--voile);
}
.ecart__facteur {
  font: 600 .74rem/1 "Inter", sans-serif; letter-spacing: .1em; text-transform: uppercase;
  color: var(--discret);
}
.ecart__rapport {
  font: 700 2.6rem/1 "Space Grotesk", sans-serif; margin: .7rem 0 .5rem;
  letter-spacing: -0.03em;
}
.ecart__phrase { font-size: .95rem; line-height: 1.5; }
.ecart__groupes {
  display: grid; grid-template-columns: 1fr auto; gap: .35rem .8rem; margin-top: .9rem;
  font-size: .85rem; color: var(--discret);
}
.ecart__groupes b { color: inherit; font-weight: 600; }
.ecart__groupes .val { text-align: right; font-variant-numeric: tabular-nums; }

/* --- Classement --- */
.classement { list-style: none; padding: 0; margin: 0; }
.classement li {
  display: flex; justify-content: space-between; align-items: center; gap: 1rem;
  padding: .6rem .2rem; border-bottom: 1px solid var(--trait); font-size: .95rem;
}
.classement li:last-child { border-bottom: 0; }
.classement .nom { display: flex; align-items: center; min-width: 0; }
.classement .rang {
  display: inline-grid; place-items: center; width: 1.6rem; height: 1.6rem;
  flex: none; border-radius: 8px; margin-right: .7rem; font: 600 .8rem "Inter", sans-serif;
  background: var(--voile-fort);
}
.classement .val {
  font: 600 1rem "Space Grotesk", sans-serif; font-variant-numeric: tabular-nums;
  white-space: nowrap;
}

/* --- Liens vers les pages, en cartes --- */
[data-testid="stPageLink"] a {
  border: 1px solid var(--trait); background: var(--voile); border-radius: 14px;
  padding: .85rem 1rem; transition: border-color .18s ease, background .18s ease;
}
[data-testid="stPageLink"] a:hover {
  border-color: color-mix(in srgb, var(--accent) 50%, transparent);
  background: var(--voile-fort);
}
[data-testid="stPageLink"] p { font-weight: 600; }

/* --- Conteneurs à bordure (panneaux des graphiques) --- */
[data-testid="stVerticalBlockBorderWrapper"] { border-radius: 16px; }

/* --- Barre latérale --- */
[data-testid="stSidebar"] h2 { font-family: "Space Grotesk", sans-serif; }

/* Mouvement réduit : pas d'animations pour qui l'a demandé. */
@media (prefers-reduced-motion: reduce) {
  .kpi, [data-testid="stPageLink"] a { transition: none; }
  .kpi:hover { transform: none; }
}
"""


def injecter_css() -> None:
    """Ajoute la feuille de style à la page."""
    st.html(f"<style>{CSS}</style>")


def entete(surtitre: str, titre: str, description: str = "") -> None:
    """En-tête de page : surtitre en pastille, grand titre, chapeau.

    ``titre`` peut contenir ``<span class="degrade">…</span>`` pour un mot
    mis en valeur ; c'est le seul HTML accepté, le reste est échappé.
    """
    paragraphe = f"<p>{escape(description)}</p>" if description else ""
    st.html(
        f'<header class="entete"><span class="surtitre">{escape(surtitre)}</span>'
        f"<h1>{titre}</h1>{paragraphe}</header>"
    )


def section(titre: str, sous_titre: str = "") -> None:
    """Titre de section avec une phrase d'explication optionnelle."""
    texte = f"<p>{escape(sous_titre)}</p>" if sous_titre else ""
    st.html(f'<div class="section"><h2>{escape(titre)}</h2>{texte}</div>')


@dataclass(frozen=True)
class CarteChiffre:
    """Une carte de chiffre clé.

    Attributes:
        titre: Nom de l'indicateur.
        valeur: Valeur formatée (sans unité).
        unite: Unité affichée en petit après la valeur.
        legende: Phrase de lecture sous la valeur.
        jauge: Remplissage de la jauge, entre 0 et 1.
        badge: Petite étiquette en haut à droite (ex. « 33 États »).
        alerte: Avertissement (ex. effectif faible).
    """

    titre: str
    valeur: str
    unite: str
    legende: str
    jauge: float
    badge: str = ""
    alerte: str = ""


def cartes_chiffres(cartes: list[CarteChiffre]) -> None:
    """Grille de cartes de chiffres clés."""
    blocs = []
    for carte in cartes:
        badge = f'<span class="badge">{escape(carte.badge)}</span>' if carte.badge else ""
        alerte = (
            f'<div class="alerte" role="note">⚠ {escape(carte.alerte)}</div>'
            if carte.alerte
            else ""
        )
        largeur = max(0.0, min(carte.jauge, 1.0)) * 100
        blocs.append(
            f'<article class="kpi" aria-label="{escape(carte.titre)}">'
            f'<div class="kpi__titre">{escape(carte.titre)}</div>'
            f'<div class="kpi__valeur">{escape(carte.valeur)}'
            f"<small>{escape(carte.unite)}</small></div>"
            f'<div class="kpi__legende">{escape(carte.legende)}</div>'
            f'<div class="jauge" aria-hidden="true"><span style="width:{largeur:.1f}%">'
            f"</span></div>{badge}{alerte}</article>"
        )
    st.html(f'<div class="grille">{"".join(blocs)}</div>')


@dataclass(frozen=True)
class CarteEcart:
    """Carte « ce qui fait la différence »."""

    facteur: str
    rapport: str
    phrase: str
    groupe_haut: str
    valeur_haut: str
    groupe_bas: str
    valeur_bas: str


def cartes_ecarts(cartes: list[CarteEcart]) -> None:
    """Grille de cartes d'écarts entre groupes."""
    blocs = [
        f'<article class="ecart"><div class="ecart__facteur">{escape(c.facteur)}</div>'
        f'<div class="ecart__rapport degrade">{escape(c.rapport)}</div>'
        f'<div class="ecart__phrase">{escape(c.phrase)}</div>'
        f'<div class="ecart__groupes"><span><b>{escape(c.groupe_haut)}</b></span>'
        f'<span class="val">{escape(c.valeur_haut)}</span>'
        f"<span>{escape(c.groupe_bas)}</span>"
        f'<span class="val">{escape(c.valeur_bas)}</span></div></article>'
        for c in cartes
    ]
    st.html(f'<div class="grille">{"".join(blocs)}</div>')


def classement(lignes: list[tuple[str, str]], titre: str) -> None:
    """Liste numérotée (nom, valeur) sous un petit titre."""
    elements = "".join(
        f'<li><span class="nom"><span class="rang">{rang}</span>{escape(nom)}</span>'
        f'<span class="val">{escape(valeur)}</span></li>'
        for rang, (nom, valeur) in enumerate(lignes, start=1)
    )
    st.html(
        f'<div class="ecart__facteur" style="margin-bottom:.6rem">{escape(titre)}</div>'
        f'<ol class="classement">{elements}</ol>'
    )
