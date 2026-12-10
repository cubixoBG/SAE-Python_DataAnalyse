# 0002. Préparation des données : script XPT → Parquet réduit

- **Statut** : Accepté
- **Date** : 10/12/2026

## Contexte

`LLCP2024.XPT` pèse 1,1 Go (format SAS Transport, environ 450 000 répondants et plus de 300 variables). Le lire à chaque démarrage serait lent (plusieurs minutes) et consommerait trop de mémoire sur le VPS. Les réponses sont codées en nombres, avec des codes spéciaux pour « ne sait pas », « refus » ou « non posé » (7, 9, 77, 99, 88…, selon la variable).

## Décision

Un **script de préparation** séparé de l'application (par exemple `scripts/prepare_data.py`) :

1. lit le XPT une seule fois (`pandas.read_sas`) ;
2. ne garde que les colonnes du périmètre ([ADR 0005](0005-perimetre-sante-mentale.md)) et le poids `_LLCPWT` ;
3. remplace les codes de non-réponse par des valeurs manquantes et recode les modalités (libellés en français, catégories ordonnées) ;
4. vérifie le résultat (colonnes présentes, plages de valeurs) ;
5. écrit un fichier **Parquet** compressé, par exemple `data/brfss2024_sante_mentale.parquet`.

L'application ne lit que ce Parquet, mis en cache avec `st.cache_data`.

## Conséquences

- Démarrage rapide, image Docker légère (quelques dizaines de Mo de données).
- Le nettoyage est fait une fois, testé (pytest) et documenté : c'est la matière de la partie III du portfolio.
- Le Parquet est versionné dans Git s'il reste petit (moins de 50 Mo) ; sinon il est généré au build Docker. À trancher une fois le fichier produit.
- Le dictionnaire des codes (variable → modalités, codes manquants) vit dans le code, pas dans le XPT.

## Options écartées

- **Lire le XPT dans l'application** : trop lent et trop gourmand en mémoire.
- **DuckDB** : très performant, mais plus technique à justifier, et le volume réduit ne le nécessite pas.
