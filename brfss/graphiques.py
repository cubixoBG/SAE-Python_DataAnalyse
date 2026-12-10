"""Construction des graphiques Plotly de l'application (voir l'ADR 0004).

Règles communes : marques fines séparées par un liseré blanc de 2 px, grille
discrète, titres et axes en français, valeurs au survol. Chaque graphique a
un tableau équivalent dans l'interface.
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from brfss.indicateurs import BLEU_SERIE, GRIS_SANS_DONNEES, SEQUENTIEL, Indicateur
from brfss.variables import NOMS_ETATS

TEXTE = "#191919"
TEXTE_SECONDAIRE = "#666666"
GRILLE = "#e5e5e5"
ENSEMBLE = "Ensemble"


class FabriqueGraphiques:
    """Fabrique les figures Plotly à partir des tableaux agrégés."""

    def carte(self, valeurs: pd.DataFrame, colonne: str, titre: str) -> go.Figure:
        """Carte des États colorée par ``colonne``.

        Args:
            valeurs: Une ligne par État (colonne ``etat`` en abréviation postale).
            colonne: Colonne à représenter (``pourcentage`` ou ``moyenne``).
            titre: Titre de la légende de couleur.
        """
        donnees = valeurs.assign(
            nom=valeurs["etat"].astype(str).map(NOMS_ETATS),
            valeur=valeurs[colonne].round(1),
        )
        figure = px.choropleth(
            donnees,
            locations=donnees["etat"].astype(str),
            locationmode="USA-states",
            color="valeur",
            scope="usa",
            color_continuous_scale=SEQUENTIEL,
            hover_name="nom",
            hover_data={"valeur": ":.1f", "effectif": ":,"},
            labels={"valeur": titre, "effectif": "Répondants"},
        )
        figure.update_traces(marker_line_color="white", marker_line_width=1)
        figure.update_geos(
            showland=True, landcolor=GRIS_SANS_DONNEES, showlakes=False,
            bgcolor="rgba(0,0,0,0)",
        )
        figure.update_layout(
            coloraxis_colorbar={"title": {"text": titre}, "thickness": 12},
        )
        return self._habiller(figure, hauteur=480)

    def repartition(
        self,
        valeurs: pd.DataFrame,
        indicateur: Indicateur,
        modalites: list[str],
        facteur: str | None,
        libelle_facteur: str = "",
    ) -> go.Figure:
        """Barres horizontales empilées à 100 % : répartition des réponses.

        Args:
            valeurs: Sortie de ``AgregateurPondere.repartition``.
            indicateur: Indicateur représenté (donne les couleurs).
            modalites: Modalités de l'indicateur, dans l'ordre.
            facteur: Colonne de croisement, ou ``None`` pour une barre unique.
            libelle_facteur: Titre de l'axe vertical.
        """
        axe = facteur or "groupe"
        donnees = valeurs if facteur else valeurs.assign(groupe=ENSEMBLE)
        donnees = donnees.assign(
            etiquette=donnees["pourcentage"].map(
                lambda p: f"{p:.0f} %" if p >= 8 else ""
            )
        )
        figure = px.bar(
            donnees,
            x="pourcentage",
            y=donnees[axe].astype(str),
            color=indicateur.colonne,
            orientation="h",
            text="etiquette",
            category_orders={indicateur.colonne: modalites},
            # Couleur liée à la modalité, pas à son rang : une modalité
            # absente après filtrage ne décale pas les autres.
            color_discrete_map=dict(
                zip(modalites, indicateur.couleurs, strict=True)
            ),
            custom_data=["effectif"],
            labels={"pourcentage": "Part pondérée (%)", "y": libelle_facteur},
        )
        figure.update_traces(
            marker_line_color="white",
            marker_line_width=2,
            textposition="inside",
            insidetextanchor="middle",
            hovertemplate=(
                "%{y}<br>%{fullData.name} : %{x:.1f} %"
                "<br>%{customdata[0]:,} répondants<extra></extra>"
            ),
        )
        figure.update_layout(
            barmode="stack",
            legend={
                "orientation": "h", "y": 1.02, "yanchor": "bottom", "x": 0,
                "title": {"text": ""}, "traceorder": "normal",
            },
            xaxis={"range": [0, 100], "ticksuffix": " %"},
            yaxis={"autorange": "reversed", "title": {"text": libelle_facteur}},
        )
        nb_barres = donnees[axe].nunique()
        return self._habiller(figure, hauteur=140 + 42 * nb_barres)

    def barres(
        self,
        valeurs: pd.DataFrame,
        colonne: str,
        facteur: str,
        titre_valeur: str,
        libelle_facteur: str = "",
        suffixe: str = "",
    ) -> go.Figure:
        """Barres horizontales d'une seule série (moyenne ou part par groupe).

        Args:
            valeurs: Une ligne par modalité de ``facteur``.
            colonne: Colonne à représenter (``moyenne`` ou ``pourcentage``).
            facteur: Colonne des groupes.
            titre_valeur: Titre de l'axe des valeurs.
            libelle_facteur: Titre de l'axe des groupes.
            suffixe: Unité affichée après les valeurs (ex. ``" %"``).
        """
        figure = px.bar(
            valeurs,
            x=colonne,
            y=valeurs[facteur].astype(str),
            orientation="h",
            text=valeurs[colonne].map(lambda v: f"{v:.1f}{suffixe}"),
            custom_data=["effectif"],
            labels={colonne: titre_valeur, "y": libelle_facteur},
        )
        figure.update_traces(
            marker_color=BLEU_SERIE,
            marker_cornerradius=4,
            textposition="outside",
            textfont_color=TEXTE,
            cliponaxis=False,
            hovertemplate=(
                f"%{{y}}<br>{titre_valeur} : %{{x:.1f}}{suffixe}"
                "<br>%{customdata[0]:,} répondants<extra></extra>"
            ),
        )
        figure.update_layout(
            yaxis={"autorange": "reversed", "title": {"text": libelle_facteur}},
            xaxis={"ticksuffix": suffixe},
            bargap=0.35,
        )
        return self._habiller(figure, hauteur=120 + 38 * len(valeurs))

    @staticmethod
    def _habiller(figure: go.Figure, hauteur: int) -> go.Figure:
        """Applique le style commun : fond transparent, grille discrète."""
        figure.update_layout(
            height=hauteur,
            margin={"l": 10, "r": 30, "t": 40, "b": 10},
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font={"color": TEXTE, "size": 14},
            hoverlabel={"bgcolor": "white", "font_color": TEXTE},
        )
        figure.update_xaxes(gridcolor=GRILLE, zeroline=False, color=TEXTE_SECONDAIRE)
        figure.update_yaxes(showgrid=False, color=TEXTE_SECONDAIRE)
        return figure
