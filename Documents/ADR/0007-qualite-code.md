# 0007. Qualité : pytest, ruff, CI GitHub Actions, accessibilité

- **Statut** : Accepté
- **Date** : 10/12/2026

## Contexte

Niveau 3 du syllabus : programmation orientée objet, gestion d'erreurs, docstrings. Compétences CE4.01 (accessibilité), CE4.03 (code fonctionnel, sobre, réutilisable) et CE4.04 (outils de développement itératif).

## Décision

**Code**
- Le code métier (chargement, nettoyage, agrégations pondérées, graphiques) est séparé de l'interface Streamlit, dans un paquet Python dédié, organisé en classes (par exemple chargeur de données, filtre, agrégateur, fabrique de graphiques).
- Toutes les fonctions et classes publiques ont une docstring.
- Les erreurs prévisibles (fichier absent, colonne manquante, filtre sans résultat) lèvent des exceptions explicites et s'affichent proprement dans l'interface (`st.error`, `st.warning`).

**Outils**
- **pytest** : tests du nettoyage des codes, des recodages et des calculs pondérés, sur de petits jeux de données fabriqués (pas le XPT).
- **ruff** : linter et formateur, configuré dans `pyproject.toml`.
- **GitHub Actions** : ruff et pytest à chaque push et pull request ; construction de l'image Docker et publication sur Docker Hub depuis `main`.

**Accessibilité**
- Palettes lisibles par les daltoniens, jamais d'information portée par la couleur seule.
- Contrastes vérifiés (thème Streamlit), titres et libellés explicites en français.
- Chaque graphique a un tableau de données équivalent (exportable en CSV).
- Deux thèmes, clair et sombre, qui suivent le réglage du système ; les couleurs des données sont lisibles sur les deux fonds, et les couleurs de structure (rampe de la carte, liserés) changent avec le thème.
- Texte de grande taille en dégradé : chaque couleur dépasse 3:1 sur les deux fonds.
- Animations désactivées si le système demande de réduire les mouvements (`prefers-reduced-motion`).
- Polices (Inter, Space Grotesk) chargées depuis Google Fonts, avec repli sur les polices système.

## Conséquences

- Les tests et le linter tournent sans Python sur le PC de l'IUT, grâce à la CI.
- Ces choix fournissent les preuves de la partie IV du portfolio (captures de la CI, extraits de tests).

## Options écartées

- **Pas de tests** : rien pour prouver que les calculs pondérés sont justes.
- **black + flake8** : remplacés par ruff seul, plus rapide et en un seul outil.
