# Décisions d'architecture (ADR)

Chaque fichier consigne une décision importante : son contexte, le choix fait, ce qu'il implique et les options écartées. On ne revient pas sur une décision sans écrire un nouvel ADR qui la remplace (statut « Remplacé par… »).

| N° | Décision | Statut |
|---|---|---|
| [0001](0001-framework-streamlit.md) | Framework : Streamlit | Accepté |
| [0002](0002-preparation-donnees-parquet.md) | Préparation des données : script XPT → Parquet réduit | Accepté |
| [0003](0003-ponderation.md) | Pondération des résultats avec `_LLCPWT` | Accepté |
| [0004](0004-visualisation-plotly.md) | Graphiques : Plotly | Accepté |
| [0005](0005-perimetre-sante-mentale.md) | Périmètre : santé mentale et lien social | Accepté |
| [0006](0006-deploiement-docker-vps.md) | Déploiement : Docker Hub + VPS | Accepté |
| [0007](0007-qualite-code.md) | Qualité : pytest, ruff, CI, accessibilité | Accepté |
| [0008](0008-workflow-git.md) | Branches Git : `main` ← `dev` ← branches de travail | Accepté |

## Modèle

```markdown
# NNNN. Titre

- **Statut** : Proposé | Accepté | Remplacé par NNNN
- **Date** : JJ/MM/AAAA

## Contexte
## Décision
## Conséquences
## Options écartées
```
