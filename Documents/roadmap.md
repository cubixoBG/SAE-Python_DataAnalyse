# Roadmap

*Dernière mise à jour : 10/12/2026.* Les décisions sont dans [ADR/](ADR/README.md), le contexte dans [context.md](context.md).

## Étape 0 : Cadrage (10/12/2026)

- [x] Dépôt GitHub, branches `main` / `dev`, `.gitignore`, README.
- [x] Questionnaire de cadrage, `context.md`, ADR 0001 à 0008, roadmap.

## Étape 1 : Données (atelier, période 1 : 10-11/12/2026)

Objectif : un Parquet propre, compris et documenté.

- [x] Structure du projet : paquet `brfss/`, `pyproject.toml` (dépendances, ruff, pytest), `uv.lock`.
- [x] Script de préparation : lecture du XPT, sélection des colonnes, codes de non-réponse → valeurs manquantes, libellés en français ([ADR 0002](ADR/0002-preparation-donnees-parquet.md)).
- [x] Mesurer quels États ont posé le module Social Determinants, et dans quelle version du questionnaire (`QSTVER`) ; trancher la question des poids du module ([ADR 0003](ADR/0003-ponderation.md)).
- [x] Agrégations pondérées (`AgregateurPondere`) + tests pytest.
- [x] CI GitHub Actions : ruff + pytest.

**Fait quand** : le Parquet existe, les tests passent en CI, les États couverts sont notés dans `context.md`.

## Étape 2 : Application (prévue du 04 au 06/01/2027, faite le 10/12/2026)

Objectif : une appli Streamlit complète, au niveau 3.

- [x] Chargement du Parquet avec `st.cache_data`, gestion des erreurs (fichier absent, filtre vide).
- [x] Filtres globaux dans la barre latérale (`st.session_state`).
- [x] Page d'accueil : présentation, chiffres clés.
- [x] Page carte des États (Plotly, `MENTHLTH` par défaut, variables du module sur les États couverts).
- [x] Page croiseur de 2 variables (indicateur × facteur, graphique adapté).
- [x] Page méthodologie + export CSV.
- [x] Accessibilité : palette, contrastes, tableaux équivalents ([ADR 0007](ADR/0007-qualite-code.md)).

**Fait quand** : toutes les pages fonctionnent en local, les tests passent.

## Étape 3 : Livraison (06-07/01/2027, rendu le 07/01 à 16 h)

- [ ] `Dockerfile` et test de l'image en local.
- [ ] Publication de l'image sur Docker Hub (à la main ou par la CI depuis `main`).
- [ ] Déploiement sur le VPS, lien du site ([ADR 0006](ADR/0006-deploiement-docker-vps.md)).
- [ ] Fusion `dev` → `main` (avec accord), README complété (installation, lancement, liens).
- [ ] Archive du code + fichier avec le lien GitHub et le lien du site.

## Étape 4 : Portfolio (rendu le 14/01/2027 à 18 h)

5 pages maximum hors annexes, avec captures d'écran comme preuves. Plan imposé :

1. Contexte : objectifs, contraintes, lien vers les données, tableau des AC et CE.
2. Recherches préliminaires : choix des données (taille, variables), justification de Streamlit.
3. Données et visualisations : traitements (filtrage, nettoyage, pondération), choix des graphiques.
4. Programmation : architecture POO, gestion d'erreurs, cache, tests, CI.
5. Conclusion et prise de recul.

## Étape 5 : Valorisation (rendu le 17/01/2027)

- [ ] Choisir le format (vidéo démo, post réseaux, visuels…) : **question ouverte**.
- [ ] Produire et publier.

## Risques

| Risque | Parade |
|---|---|
| Peu d'États ont posé le module Social Determinants | `MENTHLTH` couvre tous les États ; limites expliquées dans la page méthodologie |
| Poids spécifiques au module non disponibles | Résolu : 6 États gardés avec `_LLCPWT`, limite expliquée (ADR 0003) |
| Pas de Python sur le PC de l'IUT | Résolu : Python installé avec uv dans le profil utilisateur ; tests aussi en CI |
| Mémoire limitée sur le VPS | Parquet réduit, cache Streamlit |
