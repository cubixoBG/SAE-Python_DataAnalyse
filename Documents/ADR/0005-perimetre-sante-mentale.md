# 0005. Périmètre : santé mentale et lien social

- **Statut** : Accepté
- **Date** : 10/12/2026

## Contexte

Le BRFSS 2024 couvre des dizaines de thèmes. Il faut un angle clair, avec plus de 2 variables (niveau 3), défendable dans le portfolio.

Les variables de santé mentale les plus parlantes (solitude, soutien, satisfaction de vie) viennent du module optionnel **Social Determinants**, que seuls certains États ont posé. À l'inverse, `MENTHLTH` (jours de mauvaise santé mentale) est posée dans tous les États.

## Décision

**Indicateurs de santé mentale** :

- `SDLONELY` : sentiment de solitude ;
- `EMTSUPRT` : soutien social et émotionnel ;
- `LSATISFY` : satisfaction de vie ;
- `MENTHLTH` / `_MENT14D` : jours de mauvaise santé mentale, en complément, pour couvrir tous les États (notamment sur la carte).

**Facteurs de croisement** :

- socio-démographie : `_AGEG5YR` / `_AGE_G`, `_SEX`, `_INCOMG1`, `_EDUCAG`, `EMPLOY1`, `MARITAL`, `_URBSTAT`, `_STATE` ;
- accès aux soins : `_HLTHPL2`, `PERSDOC3`, `MEDCOST1`, `CHECKUP1`.

## Conséquences

- Les analyses des 3 variables du module portent sur les seuls États qui l'ont posé : l'interface l'indique (États en gris sur la carte, mention dans les graphiques et la page méthodologie).
- La carte nationale s'appuie sur `MENTHLTH` par défaut ; les 3 variables du module y sont disponibles pour les États couverts.
- Le nombre d'États couverts est mesuré par le script de préparation et noté dans [context.md](../context.md).

## Options écartées

- **Jours de mal-être + dépression seuls** : couverture complète, mais angle moins original.
- **Module ACE (enfance difficile)** : sujet sensible, couverture partielle aussi.
- **Explorateur libre de toutes les variables** : difficile à rendre lisible, dilue le propos.
