# À faire sur le PC perso

*Créé le 10/12/2026.* Le PC de l'IUT n'a pas Python : ces étapes lancent le code de conversion et vérifient qu'il marche. Coche au fur et à mesure.

Les commandes sont pour Windows (PowerShell). Sur Mac ou Linux, voir les variantes indiquées.

## 1. Vérifier les outils

- [ ] **Python 3.11 ou plus** : `python --version`. Sinon, installer depuis [python.org](https://www.python.org/downloads/) en cochant « Add python.exe to PATH ».
- [ ] **Git** : `git --version`.
- [ ] **Docker** (pour plus tard, pas indispensable aujourd'hui) : `docker --version`. Sinon, installer Docker Desktop.

## 2. Récupérer le projet

Première fois :

```powershell
git clone https://github.com/cubixoBG/SAE-Python_DataAnalyse.git
cd SAE-Python_DataAnalyse
git config user.name "cubixoBG"
git config user.email "cubixoBG@users.noreply.github.com"
```

Si le dossier existe déjà : `git pull`.

Puis passer sur la branche du code de conversion :

```powershell
git switch feature/preparation-donnees
```

- [ ] Le dossier `brfss/` et le fichier `scripts/prepare_data.py` sont bien là.

## 3. Mettre le fichier de données

Le fichier `LLCP2024.XPT` (1,1 Go) n'est pas sur GitHub. Deux façons de le récupérer :

- le copier depuis le PC de l'IUT (clé USB, disque réseau…) ;
- ou le télécharger sur [cdc.gov/brfss/annual_data/annual_2024.html](https://www.cdc.gov/brfss/annual_data/annual_2024.html) (fichier « SAS Transport Format », en zip), puis le dézipper.

- [ ] Le fichier est à cet endroit exact : `Documents/dataset_brfss2024/LLCP2024.XPT`.

## 4. Installer l'environnement Python

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

Sur Mac ou Linux : `source .venv/bin/activate` à la place de la 2e ligne.

Si PowerShell refuse d'activer l'environnement (« l'exécution de scripts est désactivée ») : `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, puis recommencer.

- [ ] L'installation se termine sans erreur.

## 5. Lancer les tests

```powershell
pytest
ruff check .
```

- [ ] `pytest` affiche « 10 passed ».
- [ ] `ruff check .` affiche « All checks passed! ».

## 6. Lancer la conversion

```powershell
python scripts/prepare_data.py
```

Ça prend quelques minutes (lecture de 1,1 Go). Le script affiche sa progression.

- [ ] Le fichier `data/brfss2024_sante_mentale.parquet` existe. Noter sa taille : ______ Mo.
- [ ] Le fichier `data/rapport_couverture_module.csv` existe.
- [ ] Noter la dernière ligne affichée (« Module Social Determinants posé dans X États sur Y ») : ______

## 7. Renvoyer les résultats à Claude

Copier-coller dans la conversation :

- [ ] tout ce qu'ont affiché `pytest`, `ruff check .` et `python scripts/prepare_data.py`, **surtout les lignes WARNING et ERROR** ;
- [ ] le contenu de `data/rapport_couverture_module.csv` ;
- [ ] la taille du Parquet.

Avec ça, Claude corrige le code si besoin, tranche la question des poids du module ([ADR 0003](ADR/0003-ponderation.md)) et décide si le Parquet va dans Git (seuil : 50 Mo).

## Ne pas faire

- Ne pas commiter `LLCP2024.XPT` (il est déjà exclu par le `.gitignore`).
- Ne pas commiter `data/` tant que la décision sur le Parquet n'est pas prise.
- Ne rien pousser sur `main` (voir [ADR 0008](ADR/0008-workflow-git.md)).
