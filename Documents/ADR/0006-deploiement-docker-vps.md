# 0006. Déploiement : image Docker sur Docker Hub, lancée sur un VPS

- **Statut** : Accepté
- **Date** : 10/12/2026

## Contexte

Le syllabus demande une image Docker du projet et un lien vers le site en ligne. Un VPS personnel est disponible.

## Décision

- Un `Dockerfile` construit l'image de l'application (image Python « slim », dépendances, code, Parquet réduit, `streamlit run` sur le port 8501).
- L'image est publiée sur **Docker Hub** pour le rendu final.
- Le VPS fait tourner le conteneur depuis Docker Hub ; le lien du site est celui du VPS.

## Conséquences

- L'image est autonome : `docker run -p 8501:8501 <image>` suffit, sans télécharger le XPT (voir [ADR 0002](0002-preparation-donnees-parquet.md)).
- Le Dockerfile et un éventuel `docker-compose.yml` sont versionnés dans le dépôt.
- La publication sur Docker Hub peut être automatisée par GitHub Actions sur `main` (voir [ADR 0007](0007-qualite-code.md)). Les identifiants Docker Hub vont dans les secrets du dépôt GitHub, jamais dans le code.
- Le PC de l'IUT n'a pas Docker : la construction et les tests de l'image se font sur le PC personnel, le VPS ou en CI.
- À prévoir sur le VPS : reverse proxy, HTTPS et nom de domaine (question ouverte).

## Options écartées

- **Streamlit Community Cloud** : simple, mais ne répond pas à l'exigence d'image Docker.
- **Render / Railway** : offres gratuites limitées, inutiles avec un VPS.
