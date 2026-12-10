"""Construction des graphiques Plotly de l'application (voir l'ADR 0004).

Règles communes : marques fines séparées par un liseré de la couleur du fond,
grille discrète, titres et axes en français, valeurs au survol. Les couleurs
du texte et de la grille sont laissées au thème Streamlit (clair ou sombre).
Chaque graphique a un tableau équivalent dans l'interface.
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from brfss.indicateurs import BLEU_SERIE, SOMBRE, Ambiance, Indicateur
from brfss.variables import NOMS_ETATS

POLICE = "Inter, system-ui, sans-serif"
ENSEMBLE = "Ensemble"
TEXTE_SUR_CLAIR = "#12162a"
TEXTE_SUR_FONCE = "#ffffff"


def couleur_texte(fond: str) -> str:
    """Couleur de texte lisible sur ``fond`` (hexadécimal ``#rrggbb``)."""
    rouge, vert, bleu = (int(fond[i : i + 2], 16) / 255 for i in (1, 3, 5))

    def lineaire(canal: float) -> float:
        if canal <= 0.04045:
            return canal / 12.92
        return ((canal + 0.055) / 1.055) ** 2.4

    luminance = (
        0.2126 * lineaire(rouge) + 0.7152 * lineaire(vert) + 0.0722 * lineaire(bleu)
    )
    # Seuil où le contraste avec le blanc égale le contraste avec le noir.
    return TEXTE_SUR_CLAIR if luminance > 0.179 else TEXTE_SUR_FONCE


class FabriqueGraphiques:
    """Fabrique les figures Plotly à partir des tableaux agrégés.

    Args:
        ambiance: Couleurs de structure du thème affiché (clair ou sombre).
    """

    def __init__(self, ambiance: Ambiance = SOMBRE) -> None:
        self.ambiance = ambiance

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
            color_continuous_scale=list(self.ambiance.sequentiel),
            hover_name="nom",
            hover_data={"valeur": ":.1f", "effectif": ":,"},
            labels={"valeur": titre, "effectif": "Répondants"},
        )
        figure.update_traces(
            marker_line_color=self.ambiance.surface, marker_line_width=1.2
        )
        figure.update_geos(
            showland=True,
            landcolor=self.ambiance.sans_donnees,
            showlakes=False,
            showframe=False,
            showcoastlines=False,
            subunitcolor=self.ambiance.surface,
            bgcolor="rgba(0,0,0,0)",
        )
        figure.update_layout(
            coloraxis_colorbar={
                "title": {"text": titre, "side": "top"},
                "thickness": 10,
                "len": 0.6,
                "outlinewidth": 0,
                "orientation": "h",
                "y": -0.02,
                "x": 0.5,
                "xanchor": "center",
            },
        )
        return self._habiller(figure, hauteur=440, marges={"t": 0, "b": 30})

    def repartition(
        self,
        valeurs: pd.DataFrame,
        indicateur: Indicateur,
        modalites: list[str],
        facteur: str | None,
    ) -> go.Figure:
        """Barres horizontales empilées à 100 % : répartition des réponses.

        Args:
            valeurs: Sortie de ``AgregateurPondere.repartition``.
            indicateur: Indicateur représenté (donne les couleurs).
            modalites: Modalités de l'indicateur, dans l'ordre.
            facteur: Colonne de croisement, ou ``None`` pour une barre unique.
        """
        axe = facteur or "groupe"
        donnees = valeurs if facteur else valeurs.assign(groupe=ENSEMBLE)
        donnees = donnees.assign(
            etiquette=donnees["pourcentage"].map(
                lambda p: f"{p:.0f} %" if p >= 8 else ""
            )
        )
        couleurs = dict(zip(modalites, indicateur.couleurs, strict=True))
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
            color_discrete_map=couleurs,
            custom_data=["effectif"],
        )
        figure.update_traces(
            marker_line_color=self.ambiance.surface,
            marker_line_width=2,
            textposition="inside",
            insidetextanchor="middle",
            hovertemplate=(
                "%{y}<br>%{fullData.name} : %{x:.1f} %"
                "<br>%{customdata[0]:,} répondants<extra></extra>"
            ),
        )
        for trace in figure.data:
            trace.textfont = {"color": couleur_texte(couleurs[trace.name]), "size": 13}
        figure.update_layout(
            barmode="stack",
            bargap=0.28,
            legend={
                "orientation": "h", "y": 1.0, "yanchor": "bottom", "x": 0,
                "title": {"text": ""}, "traceorder": "normal",
            },
            xaxis={"range": [0, 100], "ticksuffix": " %", "title": {"text": ""}},
            yaxis={"autorange": "reversed", "title": {"text": ""}},
        )
        nb_barres = donnees[axe].nunique()
        return self._habiller(figure, hauteur=130 + 44 * nb_barres)

    def barres(
        self,
        valeurs: pd.DataFrame,
        colonne: str,
        facteur: str,
        titre_valeur: str,
        suffixe: str = "",
    ) -> go.Figure:
        """Barres horizontales d'une seule série (moyenne ou part par groupe).

        Args:
            valeurs: Une ligne par modalité de ``facteur``.
            colonne: Colonne à représenter (``moyenne`` ou ``pourcentage``).
            facteur: Colonne des groupes.
            titre_valeur: Titre de l'axe des valeurs.
            suffixe: Unité affichée après les valeurs (ex. ``" %"``).
        """
        figure = px.bar(
            valeurs,
            x=colonne,
            y=valeurs[facteur].astype(str),
            orientation="h",
            text=valeurs[colonne].map(lambda v: f"{v:.1f}{suffixe}".replace(".", ",")),
            custom_data=["effectif"],
        )
        figure.update_traces(
            marker_color=BLEU_SERIE,
            marker_cornerradius=4,
            textposition="outside",
            cliponaxis=False,
            hovertemplate=(
                f"%{{y}}<br>{titre_valeur} : %{{x:.1f}}{suffixe}"
                "<br>%{customdata[0]:,} répondants<extra></extra>"
            ),
        )
        figure.update_layout(
            yaxis={"autorange": "reversed", "title": {"text": ""}},
            xaxis={"ticksuffix": suffixe, "title": {"text": titre_valeur}},
            bargap=0.4,
        )
        return self._habiller(figure, hauteur=120 + 40 * len(valeurs))

    @staticmethod
    def _habiller(
        figure: go.Figure, hauteur: int, marges: dict[str, int] | None = None
    ) -> go.Figure:
        """Style commun : fond transparent, police, grille discrète."""
        figure.update_layout(
            height=hauteur,
            margin={"l": 8, "r": 40, "t": 36, "b": 8, **(marges or {})},
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font={"family": POLICE, "size": 14},
            separators=", ",
        )
        figure.update_xaxes(
            gridcolor="rgba(139,147,167,0.18)", zeroline=False, showline=False
        )
        figure.update_yaxes(showgrid=False, showline=False, ticks="")
        return figure
