# 0001. Framework : Streamlit

- **Statut** : Accepté
- **Date** : 10/12/2026

## Contexte

Le syllabus impose Streamlit ou Django. Le projet est une application d'exploration de données, réalisée seul, sur 6 jours d'atelier. Le niveau 3 exige une mise en cache.

## Décision

L'application est construite avec **Streamlit**, en application multipage (`pages/`).

## Conséquences

- Interface et widgets (filtres, sélecteurs) disponibles directement : le temps va aux données et aux visualisations.
- Mise en cache native : `st.cache_data` pour les données et les agrégats, `st.cache_resource` si besoin.
- Les filtres globaux passent par `st.session_state` pour être partagés entre les pages.
- Moins de contrôle sur le HTML et le CSS : l'accessibilité (CE4.01) se travaille par le thème (`.streamlit/config.toml`), les libellés et les palettes (voir [ADR 0007](0007-qualite-code.md)).
- AC34.01 et AC34.02 se défendent ainsi : Streamlit exécute le code Python côté serveur et génère une interface React côté client ; l'interactivité (AC34.03) repose sur les widgets et les graphiques Plotly.

## Options écartées

- **Django** : contrôle total du web, mais modèles, vues, templates et intégration des graphiques à écrire à la main. Trop coûteux pour le temps disponible.
- **Django + front JavaScript** : couvre le mieux AC34.01, mais deux applications à construire.
