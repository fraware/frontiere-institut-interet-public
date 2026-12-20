# Relevés documentaires d’octobre et novembre 2026

Ces relevés décrivent des états successifs des sources. Ils servent à examiner un changement de contenu ou de couverture. Pour reconstruire les index publiés, employer les données et le code d’une même révision de la branche principale.

La date du tableau est celle de la révision Git. La date d’observation figure dans chaque relevé. La colonne des fichiers compte les chemins modifiés par rapport au parent de la révision, toutes extensions confondues.

| Date de révision | Source | Fichiers modifiés | Interprétation |
| --- | --- | ---: | --- |
| 2026-10-14 | [Marchés de la direction générale des finances publiques](https://github.com/fraware/frontiere-institut-interet-public/commit/0b00bd94c90f1707463b32db4251479d04b81e70) | 1 | Le relevé XML cumule 50 fichiers. Les identités de marché doivent être rapprochées avant de recalculer le bilan commun. |
| 2026-10-15 | [Annuaire et géographie administrative](https://github.com/fraware/frontiere-institut-interet-public/commit/7090ab02468563ecbf1ac7df750a0a969dbc7cd6) | 160 | Les relations administratives dépendent du millésime des territoires et de l’annuaire. Utiliser les trois manifestes de cette révision ensemble. |
| 2026-10-17 | [Échantillon des attributions au format JSON](https://github.com/fraware/frontiere-institut-interet-public/commit/85db615f1186730aeb879b168a42d010845bd4e8) | 1 | Le relevé porte sur un fichier de l’Agence pour l’informatique financière de l’État. Il ne couvre pas le mois entier. |
| 2026-10-18 | [Publications institutionnelles](https://github.com/fraware/frontiere-institut-interet-public/commit/b988f5dd03665c30eaa165f9c8707b3134ab71f5) | 2 | Les 11 alertes sur les 15 sources suivies sont des signaux de vérification. Le changement d’une empreinte doit être interprété à partir des deux versions du document. |
| 2026-10-18 | [Publications de l’Agence nationale de la recherche](https://github.com/fraware/frontiere-institut-interet-public/commit/0d3df68463b8af77ad694289f3df294327e9c52f) | 1 | Six points de consultation. Une révision de texte laisse ouverte la date de financement. |
| 2026-10-19 | [Avis de marchés et offres d’emploi](https://github.com/fraware/frontiere-institut-interet-public/commit/6c5ed1a7d3d64bef5ab0380dd95a436d75daadd3) | 194 | Le lot contient un état à 6 331 avis. L’index de référence à 6 297 avis repose sur une autre version. Comparer les identifiants avant toute interprétation de l’écart. |
| 2026-10-19 | [Canaux de publication](https://github.com/fraware/frontiere-institut-interet-public/commit/2ab179780473ebd7ce06f1b2bf356c4f3921bd46) | 2 | L’inventaire contient 601 entrées d’éditeurs. Cette unité diffère du nombre d’organismes distincts. |
| 2026-10-19 | [Flux d’actualité](https://github.com/fraware/frontiere-institut-interet-public/commit/63c413798d90f177180b25e92df18844f1fc3ad3) | 2 | Le registre contient 330 observations, y compris des contenus révisés. Plusieurs observations peuvent renvoyer au même événement. |
| 2026-10-20 | [Statistiques successorales](https://github.com/fraware/frontiere-institut-interet-public/commit/7558038d3c1278a8af7d3349c21313dd028f2253) | 1 | Cinq ressources suivies. La modification d’une page de publication ne date pas la réalisation d’un traitement statistique. |
| 2026-10-21 | [Catalogue national des données publiques](https://github.com/fraware/frontiere-institut-interet-public/commit/57951b85caacfc8bae35ad978b275878fceffb2d) | 18 | Une requête a dépassé le délai imparti. La comparaison de couverture doit tenir compte de cette lacune. |
| 2026-10-21 | [Marchés enrichis BeauAMP](https://github.com/fraware/frontiere-institut-interet-public/commit/a99613e5851967e0dd87dcec65b0108cf9813d46) | 3 | Le fichier du 20 octobre comporte 151 lignes pour 62 identifiants d’avis d’attribution. Les tailles et empreintes des 46 fichiers concordent avec le manifeste du lot. |
| 2026-10-21 | [Inventaire de la commande publique](https://github.com/fraware/frontiere-institut-interet-public/commit/3e8969cacb75d0bf36544ef50a6f3eab581be164) | 1 | Trois catalogues recensés. Le relevé porte sur les métadonnées des ressources. |
| 2026-10-23 | [Délibérations locales](https://github.com/fraware/frontiere-institut-interet-public/commit/c4aa41af5a22c515984205074d7bf1d19dfdce1a) | 1 | Six des neuf fichiers examinés lors de ce passage ont été téléchargés. Trois schémas ont été refusés. Le registre conserve douze pistes. |
| 2026-11-01 | [Documents municipaux](https://github.com/fraware/frontiere-institut-interet-public/commit/87d38f082eed9385d7f2a58efbe90f9fda6119ab) | 1 | Les trois empreintes restent identiques. Seule la date du contrôle change. |

## Reproduction

Le [registre](releves_2026_10_11.json) conserve les identifiants complets des révisions, de leurs parents et de leurs arbres Git. Les liens renvoient à des objets distants. La disponibilité à long terme dépend de leur conservation sur le serveur.

Depuis la racine du dépôt, contrôler la correspondance du tableau au registre avec `python -m scripts.verifier_releves_historiques`. Pour vérifier aussi la filiation, les dates, les volumes et le périmètre des chemins dans un clone local, récupérer chaque révision et son parent puis exécuter le second contrôle.

```bash
python -c "from scripts.verifier_releves_historiques import lire_registre; print(' '.join(r['revision'] for r in lire_registre()))" | xargs git fetch --no-tags --depth=2 origin
python -m scripts.verifier_releves_historiques --objets
```

Le contrôle des objets Git porte sur la provenance des fichiers. Les conditions de collecte, la représentativité et l’interprétation des observations s’examinent séparément.

[Guide de lecture](../../docs/README.md) · [Données de référence](../README.md)
