# 0003. Pondération des résultats avec `_LLCPWT`

- **Statut** : Accepté
- **Date** : 10/12/2026

## Contexte

L'échantillon BRFSS n'est pas représentatif tel quel : certains groupes sont sur- ou sous-représentés selon le mode d'appel et le plan de sondage. Le CDC fournit `_LLCPWT`, un poids final par répondant (pondération de plan puis *raking* sur 8 marges : âge × sexe, origine, éducation, situation familiale, statut d'occupation du logement, téléphone…). Sans pondération, les pourcentages affichés seraient biaisés.

## Décision

**Tous les pourcentages et toutes les moyennes affichés sont pondérés par `_LLCPWT`.** Les effectifs bruts (nombre de répondants) restent affichés à côté, pour signaler les groupes trop petits.

Les agrégations pondérées sont regroupées dans la classe `AgregateurPondere` ([brfss/agregation.py](../../brfss/agregation.py)) et testées (pytest).

## Conséquences

- Résultats représentatifs de la population adulte de chaque État : argument fort pour CE4.02 dans le portfolio.
- Un seuil minimal d'effectif brut est appliqué (par exemple 50 répondants) : en dessous, la valeur est masquée ou signalée comme peu fiable.
- **Module Social Determinants** : pour les modules posés dans une partie seulement des versions du questionnaire d'un État (*split version*), le CDC recommande des poids propres à chaque version (`_LCPWTV1`, `_LCPWTV2`…), fournis dans des fichiers séparés. Mesure faite sur les données (10/12/2026), par État et par version (`QSTVER`) :
  - 33 États sur 53 ont posé le module ;
  - dans 27 d'entre eux, il a été posé à tous les répondants : `_LLCPWT` s'applique directement ;
  - dans 6 États (AZ, IA, KS, MA, MD, UT), il manque à une seule version du questionnaire (version 20, téléphone mobile), soit 3 à 8 % des répondants de l'État.

  **Décision : on garde ces 6 États avec `_LLCPWT`**, sans les fichiers de poids par version. Le biais est faible (moins de 8 % des répondants de ces États) et les exclure retirerait 6 États de la carte. La limite est expliquée dans la page méthodologie.
- Pas d'intervalles de confiance tenant compte du plan de sondage (`_STSTR`, `_PSU`) dans un premier temps.

## Options écartées

- **Chiffres bruts** : plus simple, mais faux pour décrire une population.
- **Interrupteur brut/pondéré** : pédagogique, mais ajoute de la complexité à chaque graphique pour peu de valeur.
