"""Page méthodologie : source, traitements, pondération, limites."""

import pandas as pd
import streamlit as st

from brfss.variables import NOMS_ETATS, VARIABLES
from interface.composants import nombre_fr, tableau_exportable
from interface.design import entete, section
from interface.donnees import donnees_ou_arret, etats_module

donnees = donnees_ou_arret()
couverts = etats_module()
tous = sorted(donnees["etat"].astype(str).unique())
non_couverts = [e for e in tous if e not in couverts]

entete(
    "Méthodologie",
    'D\'où viennent <span class="degrade">les chiffres</span>&nbsp;?',
    "La source, les traitements appliqués aux données, la pondération et "
    "les limites à garder en tête.",
)

section("Source")
st.markdown(
    "Les données viennent du **Behavioral Risk Factor Surveillance System "
    "(BRFSS) 2024**, une enquête téléphonique annuelle menée par le CDC "
    "(*Centers for Disease Control and Prevention*) avec les départements de "
    "santé des États. Elle interroge des adultes de 18 ans et plus, sur fixe et "
    "sur mobile. Les réponses sont **déclaratives**.\n\n"
    f"Le fichier 2024 compte **{nombre_fr(len(donnees), 0)} répondants** dans "
    f"**{len(tous)} États et territoires** (le Tennessee n'a pas collecté assez "
    "de données pour y figurer).\n\n"
    "[Données et documentation sur cdc.gov]"
    "(https://www.cdc.gov/brfss/annual_data/annual_2024.html)"
)

section("Traitements")
st.markdown(
    "- **Sélection** : 19 variables sur plus de 300, plus l'État et le poids.\n"
    "- **Non-réponses** : les codes « ne sait pas » et « refus » (7, 9, 77, 99) "
    "sont traités comme des valeurs manquantes et exclus des calculs. "
    "« Aucun jour » (88) devient 0 pour les jours de mal-être.\n"
    "- **Libellés** : les codes numériques sont traduits en français et les "
    "échelles gardent leur ordre (de « Toujours » à « Jamais »).\n"
    "- **Format** : le fichier SAS de 1,1 Go est converti une fois en Parquet "
    "de 4,7 Mo, lu et mis en cache par l'application."
)

section("Pondération")
st.markdown(
    "L'échantillon ne reflète pas exactement la population : certains groupes "
    "répondent plus que d'autres. Le CDC fournit un **poids** par répondant "
    "(`_LLCPWT`), calculé pour que l'échantillon corresponde à la population "
    "de chaque État (âge, sexe, origine, éducation, situation familiale…).\n\n"
    "**Tous les pourcentages et moyennes affichés sont pondérés.** Le nombre "
    "de répondants reste affiché à côté. Un groupe de **moins de 50 "
    "répondants** est masqué, car son résultat serait trop incertain."
)

section("Couverture des questions")
st.markdown(
    "La solitude, le soutien émotionnel et la satisfaction de vie viennent "
    "d'un **module optionnel** (*Social Determinants and Health Equity*), que "
    f"chaque État choisit de poser ou non. **{len(couverts)} États** l'ont posé ; "
    "les jours de mal-être sont posés partout."
)
avec, sans = st.columns(2)
with avec, st.container(border=True):
    st.markdown(f"**Module posé ({len(couverts)})**")
    st.caption(", ".join(NOMS_ETATS[e] for e in couverts))
with sans, st.container(border=True):
    st.markdown(f"**Module non posé ({len(non_couverts)})**")
    st.caption(", ".join(NOMS_ETATS[e] for e in non_couverts))
st.markdown(
    "Dans 6 États (Arizona, Iowa, Kansas, Massachusetts, Maryland, Utah), le "
    "module n'a pas été posé à 3 à 8 % des répondants (une version du "
    "questionnaire). Ils sont gardés avec le poids standard : le biais est "
    "faible."
)

section("Limites")
st.markdown(
    "- **Déclaratif** : les réponses reflètent ce que les personnes disent, "
    "pas un diagnostic.\n"
    "- **Corrélation n'est pas causalité** : un écart entre deux groupes ne "
    "dit pas pourquoi il existe.\n"
    "- **Pas d'intervalles de confiance** : les marges d'erreur liées au plan "
    "de sondage ne sont pas calculées ; le seuil de 50 répondants limite les "
    "résultats les plus fragiles.\n"
    "- **Champ** : adultes vivant en logement ordinaire, joignables par "
    "téléphone."
)

section("Variables utilisées")
dictionnaire = pd.DataFrame(
    {
        "Variable BRFSS": [v.source for v in VARIABLES],
        "Colonne": [v.nom for v in VARIABLES],
        "Libellé": [v.libelle for v in VARIABLES],
        "Modalités": [" / ".join(v.modalites.values()) for v in VARIABLES],
    }
)
tableau_exportable(dictionnaire, "dictionnaire_variables.csv", replie=False)
