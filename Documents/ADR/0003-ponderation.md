# 0003. Pondération des résultats avec `_LLCPWT`

- **Statut** : Accepté
- **Date** : 10/12/2026

## Contexte

L'échantillon BRFSS n'est pas représentatif tel quel : certains groupes sont sur- ou sous-représentés selon le mode d'appel et le plan de sondage. Le CDC fournit `_LLCPWT`, un poids final par répondant (pondération de plan puis *raking* sur 8 marges : âge × sexe, origine, éducation, situation familiale, statut d'occupation du logement, téléphone…). Sans pondération, les pourcentages affichés seraient biaisés.

## Décision

**Tous les pourcentages et toutes les moyennes affichés sont pondérés par `_LLCPWT`.** Les effectifs bruts (nombre de répondants) restent affichés à côté, pour signaler les groupes trop petits.

Les fonctions d'agrégation pondérée sont regroupées dans un module dédié et testées (pytest).

## Conséquences

- Résultats représentatifs de la population adulte de chaque État : argument fort pour CE4.02 dans le portfolio.
- Un seuil minimal d'effectif brut est appliqué (par exemple 50 répondants) : en dessous, la valeur est masquée ou signalée comme peu fiable.
- **Point à vérifier** : pour les modules optionnels posés dans une seule version du questionnaire d'un État (*split version*), le CDC recommande des poids propres à chaque version (`_LCPWTV1`, `_LCPWTV2`…), fournis dans des fichiers séparés et absents du fichier principal. Le script de préparation doit identifier les États concernés pour le module Social Determinants (variable `QSTVER`). Si ces fichiers ne sont pas utilisés, on limite l'analyse des 3 variables du module aux États qui l'ont posé à tous leurs répondants, et on l'explique dans la page méthodologie.
- Pas d'intervalles de confiance tenant compte du plan de sondage (`_STSTR`, `_PSU`) dans un premier temps.

## Options écartées

- **Chiffres bruts** : plus simple, mais faux pour décrire une population.
- **Interrupteur brut/pondéré** : pédagogique, mais ajoute de la complexité à chaque graphique pour peu de valeur.
