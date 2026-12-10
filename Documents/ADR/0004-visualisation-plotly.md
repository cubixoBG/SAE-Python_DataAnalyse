# 0004. Graphiques : Plotly

- **Statut** : Accepté
- **Date** : 10/12/2026

## Contexte

L'application doit proposer des « dispositifs interactifs sophistiqués » (AC34.03), dont une carte des États-Unis, et rester accessible (CE4.01).

## Décision

Les graphiques utilisent **Plotly** (`plotly.express` en priorité, `graph_objects` si besoin), affichés avec `st.plotly_chart`.

## Conséquences

- Survol, zoom et légendes interactives sans code supplémentaire.
- Carte choroplèthe des États native (`locationmode="USA-states"`, à partir des codes FIPS de `_STATE` convertis en abréviations).
- Une fabrique de graphiques choisit le type adapté selon les variables croisées (barres pour catégoriel × catégoriel, barres empilées à 100 % pour les échelles de fréquence, etc.).
- Accessibilité : palette lisible par les daltoniens, titres et axes explicites en français, valeurs affichées au survol et dans un tableau exportable.

## Options écartées

- **Altair** : élégant, mais cartes plus laborieuses.
- **Matplotlib / Seaborn** : graphiques statiques, pas d'interactivité.
