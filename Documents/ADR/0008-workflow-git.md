# 0008. Branches Git : `main` ← `dev` ← branches de travail

- **Statut** : Accepté
- **Date** : 10/12/2026

## Contexte

Le syllabus impose GitHub ou GitLab (CE4.04). `main` doit rester présentable à tout moment, notamment pour le rendu du 07/01/2027.

## Décision

- **`main`** : version stable, mise à jour uniquement aux étapes importantes (démo, rendu, grosse mise à jour), avec l'accord explicite du propriétaire du dépôt.
- **`dev`** : branche d'intégration.
- **Branches de travail** : une par tâche, créées depuis `dev` (`feature/…`, `fix/…`, `docs/…`), fusionnées dans `dev` avec `--no-ff`.
- Pas de `push --force` sur `main` ni sur `dev`.

Les règles détaillées sont dans [.claude/skills/workflow-git/SKILL.md](../../.claude/skills/workflow-git/SKILL.md).

## Conséquences

- L'historique montre la démarche itérative, ce qui sert de preuve pour le portfolio.
- La publication sur Docker Hub (CI) se déclenche depuis `main`, donc seulement aux étapes validées.

## Options écartées

- **Tout sur `main`** : plus simple, mais aucun filet de sécurité avant le rendu.
