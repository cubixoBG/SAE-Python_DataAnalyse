# SAE-Python_DataAnalyse

**Projet universitaire : SAÉ 501DW-1, BUT MMI, IUT du Puy-en-Velay (2026-2027)**
*Concevoir une application d'analyse et de visualisation de données avec un framework Python*

Application web Python d'analyse et de visualisation de données, construite sur le jeu de données ouvert **BRFSS 2024** (Behavioral Risk Factor Surveillance System) du CDC. C'est une enquête téléphonique annuelle menée auprès des adultes résidant aux États-Unis. Elle porte sur les habitudes de vie, les comportements à risque, les maladies chroniques et l'accès aux soins.

L'application, construite avec **Streamlit** et **Plotly**, explore la **santé mentale et le lien social** des adultes américains : solitude, soutien émotionnel, satisfaction de vie et jours de mal-être, selon l'âge, le sexe, le revenu, l'éducation, l'emploi, le milieu de vie et l'accès aux soins. Elle propose une carte des États, des filtres globaux, un croiseur de variables et une page méthodologie. Tous les résultats sont pondérés pour représenter la population.

> 🚧 Projet en cours de développement.

---

## Contexte pédagogique

Cette SAÉ (situation d'apprentissage et d'évaluation) du BUT Métiers du Multimédia et de l'Internet, parcours Développement Web, consiste à exploiter un jeu de données ouvert, multivarié et de grande taille, et à en tirer une application web avec un framework Python (Streamlit ou Django), en respectant les bonnes pratiques du langage.

C'est un travail individuel.

### Apprentissages critiques

| Code | Intitulé |
|---|---|
| AC34.01 | Développer à l'aide d'un framework de développement côté client |
| AC34.02 | Développer à l'aide d'un framework de développement côté serveur |
| AC34.03 | Développer des dispositifs interactifs sophistiqués |

### Composantes essentielles

| Code | Intitulé |
|---|---|
| CE4.01 | En se conformant aux standards du Web et aux normes d'accessibilité |
| CE4.02 | En s'appuyant sur des concepts théoriques issus de l'informatique et des sciences de l'information |
| CE4.03 | En produisant du code fonctionnel, sobre et réutilisable |
| CE4.04 | En utilisant les outils favorisant un développement itératif et collaboratif |
| CE4.05 | En veillant à la sécurité des systèmes et des données |

### Calendrier

| Étape | Dates |
|---|---|
| Ressources (cours) | 30/11/2026 au 10/12/2026 |
| Atelier, période 1 | 10/12/2026 au 11/12/2026 |
| Atelier, période 2 | 04/01/2027 au 07/01/2027 |
| Rendu technique | 07/01/2027, 16 h |
| Portfolio | 14/01/2027, 18 h |
| Valorisation | 17/01/2027 |

---

## Le jeu de données : BRFSS 2024

| | |
|---|---|
| **Producteur** | CDC (Centers for Disease Control and Prevention), avec les départements de santé des États américains |
| **Depuis** | 1984, collecte annuelle |
| **Population** | Adultes de 18 ans et plus résidant aux États-Unis (50 États, District of Columbia et certains territoires) |
| **Collecte** | Enquête téléphonique auprès des ménages, sur fixes et mobiles |
| **Nature** | Données déclaratives (*self-reported*) |
| **Structure** | Données individuelles tabulaires : variables catégorielles, ordinales et numériques, avec des poids d'échantillonnage pour produire des estimations représentatives |
| **Format** | SAS Transport (`.XPT`), environ 1 Go |

**Variables de santé** : tabagisme, consommation d'alcool, activité physique, alimentation, obésité, diabète, maladies cardiovasculaires, santé mentale, état de santé général.

**Variables sociodémographiques** : âge, sexe, niveau d'éducation, revenus, situation professionnelle, situation familiale, localisation géographique.

### Récupérer les données

Les données brutes ne sont pas versionnées dans ce dépôt, à cause de leur taille.

1. Télécharger le fichier annuel 2024 sur [cdc.gov/brfss/annual_data/annual_2024.html](https://www.cdc.gov/brfss/annual_data/annual_2024.html).
2. Placer `LLCP2024.XPT` dans `Documents/dataset_brfss2024/`.

---

## Objectifs techniques

Le syllabus définit trois niveaux d'exigence. Le projet vise le niveau 3.

**Programmation Python**
- Programmation fonctionnelle avec docstrings
- Gestion d'erreurs
- Programmation orientée objet

**Framework : Streamlit**
- Sélection de plus de 2 variables
- Traitement et visualisation des données associées
- Respect des bonnes pratiques du framework
- Mise en cache

**Livraison**
- Versionnement sur GitHub
- Image Docker du projet
- Application en ligne et accessible par un lien

---

## Structure du dépôt

```
SAE-Python_DataAnalyse/
├── Documents/
│   ├── context.md                  # Vision, périmètre et état du projet
│   ├── roadmap.md                  # Plan par étapes jusqu'aux rendus
│   ├── ADR/                        # Décisions d'architecture
│   ├── syllabus_SAE_501DW_1_2026.pdf
│   └── dataset_brfss2024/          # Données brutes (XPT non versionné)
├── brfss/                          # Code métier
│   ├── variables.py                # Variables retenues, codes et libellés
│   ├── preparation.py              # Conversion XPT → Parquet
│   ├── agregation.py               # Pourcentages et moyennes pondérés
│   ├── indicateurs.py              # Indicateurs, facteurs et couleurs
│   ├── filtres.py                  # Filtres globaux
│   └── graphiques.py               # Figures Plotly
├── app/                            # Application Streamlit
│   ├── app.py                      # Point d'entrée
│   ├── interface/                  # Cache, filtres, composants, style
│   └── vues/                       # Pages : accueil, carte, croiseur, méthodologie
├── scripts/prepare_data.py         # Lance la conversion
├── tests/                          # Tests pytest
├── data/                           # Parquet généré
├── pyproject.toml
├── .gitignore
└── README.md
```

---

## Installation et lancement

Prérequis : Python 3.11 ou plus.

```bash
pip install -e ".[dev]"
```

### Préparer les données

Convertit `LLCP2024.XPT` (1,1 Go) en un Parquet réduit et nettoyé (`data/brfss2024_sante_mentale.parquet`) :

```bash
python scripts/prepare_data.py
```

### Lancer les tests

```bash
pytest
ruff check .
```

### Lancer l'application

```bash
streamlit run app/app.py
```

Puis ouvrir http://localhost:8501.

*À venir : image Docker.*

---

## Design

- Thème sombre par défaut, dans l'esprit des pages infographie d'un quotidien : fond graphite, filets fins, un seul accent bleu, celui des données. Le thème clair reste disponible dans le menu des réglages.
- Typographies : [Red Hat Display](https://github.com/RedHatOfficial/RedHatFont) pour les titres et Red Hat Text pour le texte, sous licence SIL Open Font License 1.1, chargées depuis Google Fonts.
- Palette des données : bleu (situation favorable), gris neutre, rouge (situation défavorable), lisible par les daltoniens.

---

## Source

Centers for Disease Control and Prevention (CDC). *Behavioral Risk Factor Surveillance System Survey Data, 2024.* [cdc.gov/brfss](https://www.cdc.gov/brfss/annual_data/annual_2024.html)
