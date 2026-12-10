# Contexte du projet

*Dernière mise à jour : 10/12/2026*

## En une phrase

Une application web Streamlit qui explore la **santé mentale et le lien social** des adultes américains (solitude, soutien émotionnel, satisfaction de vie, jours de mal-être) selon leur profil socio-démographique et leur accès aux soins, à partir des données BRFSS 2024 du CDC.

## Cadre

- **SAÉ 501DW-1**, BUT MMI, IUT du Puy-en-Velay. Travail individuel.
- Syllabus : [syllabus_SAE_501DW_1_2026.pdf](syllabus_SAE_501DW_1_2026.pdf).
- Niveau visé : **niveau 3** partout (POO, gestion d'erreurs, docstrings ; plus de 2 variables ; mise en cache).
- Compétences évaluées : AC34.01 à AC34.03, CE4.01 à CE4.05 (détail dans le [README](../README.md)).

### Échéances

| Étape | Date |
|---|---|
| Atelier, période 1 | 10/12 au 11/12/2026 |
| Atelier, période 2 | 04/01 au 07/01/2027 |
| **Rendu technique** (archive du code, image Docker, lien GitHub, lien du site) | **07/01/2027, 16 h** |
| Portfolio (5 pages max hors annexes, plan imposé) | 14/01/2027, 18 h |
| Valorisation (format libre) | 17/01/2027 |

## Vision

Montrer, de façon lisible et honnête, **qui se sent seul, peu soutenu ou insatisfait de sa vie aux États-Unis**, et comment cela varie selon l'âge, le sexe, le revenu, l'éducation, l'emploi, la situation familiale, le milieu urbain ou rural, et l'accès aux soins.

Public visé : le jury de la SAÉ en priorité, puis tout visiteur curieux (l'appli doit être compréhensible sans connaître le BRFSS).

## Périmètre

### Variables

**Santé mentale et lien social** (cœur du projet, voir [ADR 0005](ADR/0005-perimetre-sante-mentale.md)) :

| Variable | Contenu | Couverture |
|---|---|---|
| `SDLONELY` | Fréquence du sentiment de solitude | Module optionnel « Social Determinants », certains États |
| `EMTSUPRT` | Fréquence du soutien social et émotionnel reçu | Idem |
| `LSATISFY` | Satisfaction de vie | Idem |
| `MENTHLTH` / `_MENT14D` | Jours de mauvaise santé mentale sur 30 (0, 1-13, 14+) | Tous les États (sert à remplir la carte nationale) |

**Socio-démographie** : âge (`_AGEG5YR` / `_AGE_G`), sexe (`_SEX`), revenu (`_INCOMG1`), éducation (`_EDUCAG`), emploi (`EMPLOY1`), situation familiale (`MARITAL`), urbain/rural (`_URBSTAT`), État (`_STATE`).

**Accès aux soins** : couverture santé (`_HLTHPL2`), médecin attitré (`PERSDOC3`), renoncement aux soins pour raison de coût (`MEDCOST1`), dernier bilan de santé (`CHECKUP1`).

**Pondération** : `_LLCPWT` (voir [ADR 0003](ADR/0003-ponderation.md)).

### Fonctionnalités

1. **Carte des États** : un indicateur par État (choroplèthe Plotly).
2. **Filtres globaux** dans la barre latérale (âge, sexe, État…), appliqués à toutes les pages.
3. **Croiseur de 2 variables** : un indicateur de santé mentale × un facteur, avec le graphique adapté.
4. **Page méthodologie** : source, pondération, codes de non-réponse, limites ; **export CSV** des tableaux affichés.

### Hors périmètre

- Autres thèmes du BRFSS (maladies chroniques, tabac, alcool, habitudes de vie…).
- Module ACE (enfance difficile) et déclin cognitif.
- Intervalles de confiance tenant compte du plan de sondage (`_STSTR`, `_PSU`) : extension possible si le temps le permet.
- Interface bilingue : l'interface est en **français**.

## Choix techniques

| Sujet | Décision | ADR |
|---|---|---|
| Framework | Streamlit | [0001](ADR/0001-framework-streamlit.md) |
| Préparation des données | Script XPT → Parquet réduit | [0002](ADR/0002-preparation-donnees-parquet.md) |
| Pondération | `_LLCPWT` partout | [0003](ADR/0003-ponderation.md) |
| Graphiques | Plotly | [0004](ADR/0004-visualisation-plotly.md) |
| Périmètre des données | Module Social Determinants + `MENTHLTH` | [0005](ADR/0005-perimetre-sante-mentale.md) |
| Déploiement | Image Docker sur Docker Hub, lancée sur un VPS personnel | [0006](ADR/0006-deploiement-docker-vps.md) |
| Qualité | pytest, ruff, GitHub Actions, accessibilité | [0007](ADR/0007-qualite-code.md) |
| Branches Git | `main` ← `dev` ← branches de travail | [0008](ADR/0008-workflow-git.md) |

## Environnement de travail

- **PC de l'IUT** (`u:\`, lecteur réseau, sans droits admin) : Python 3.12 installé avec **uv** dans le profil utilisateur. L'environnement virtuel doit être sur le disque local, car Windows refuse de charger les DLL (numpy) depuis le lecteur réseau. Avant chaque commande :
  ```bash
  export UV_PROJECT_ENVIRONMENT="C:/Users/mobonne/.venvs/sae-brfss"
  uv run pytest
  ```
- **PC personnel** : Python et Docker, pour construire et tester l'image (voir [a-faire-pc-perso.md](a-faire-pc-perso.md)).
- **CI** : GitHub Actions lance ruff et pytest à chaque push ([.github/workflows/ci.yml](../.github/workflows/ci.yml)).
- Dépôt : [github.com/cubixoBG/SAE-Python_DataAnalyse](https://github.com/cubixoBG/SAE-Python_DataAnalyse).
- Données brutes : `Documents/dataset_brfss2024/LLCP2024.XPT` (1,1 Go), **non versionné** (`.gitignore`).
- Données préparées : `data/brfss2024_sante_mentale.parquet` (4,7 Mo, 457 670 répondants, 21 colonnes), **versionné**. Régénéré par `uv run python scripts/prepare_data.py` (environ 20 secondes).

## Couverture du module Social Determinants

Mesurée sur les données le 10/12/2026 :

- **33 États sur 53** ont posé le module (solitude, soutien, satisfaction), avec 73 à 96 % de réponses selon l'État.
- **20 sans le module** : CO, CT, FL, GU, IL, KY, ME, MI, MO, NE, NV, NY, OH, OK, OR, PA, TX, VA, WA, WY. Ils apparaissent en gris sur la carte pour ces 3 variables. Le Tennessee est absent du fichier 2024 (pas assez de données collectées).
- **6 États** (AZ, IA, KS, MA, MD, UT) n'ont pas posé le module dans la version 20 du questionnaire (3 à 8 % de leurs répondants). Ils sont gardés, avec `_LLCPWT` (voir [ADR 0003](ADR/0003-ponderation.md)).
- Sur l'ensemble des répondants, environ 56 % n'ont pas de réponse au module.

## État actuel

- [x] Dépôt GitHub créé, branches `main` et `dev`.
- [x] README, `.gitignore`, documents de cadrage (ce fichier, ADR, roadmap).
- [x] Script de préparation des données et Parquet.
- [x] Agrégations pondérées (`AgregateurPondere`), tests, CI.
- [x] Application Streamlit : 4 pages (accueil, carte, croiseur, méthodologie), filtres globaux, cache, 48 tests.
- [ ] Dockerfile, image sur Docker Hub, déploiement VPS.
- [ ] Portfolio et valorisation.

## Questions ouvertes

1. **Format de la valorisation** : pas encore décidé (vidéo, post réseaux, visuels…).
2. **Nom de domaine et HTTPS** sur le VPS.
