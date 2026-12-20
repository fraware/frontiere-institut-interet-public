# Reproduire l’étude sur les avis cités au Journal officiel

[Article](../../docs/DELAIS_AVIS_JORF.md) · [Plan initial](PROTOCOLE.md) · [Collecte du 20 décembre 2026](https://github.com/fraware/frontiere-institut-interet-public/actions/runs/50683181099)

## Recalcul à partir des tables

Depuis la racine du dépôt, avec Python 3.11 ou 3.12 et sa bibliothèque standard, exécuter la commande suivante.

```sh
python -m scripts.mesurer_visas > bilan.json
```

Le bilan contient les effectifs par nature, les délais par organisme et par formation de la HAS, les retraits successifs, les seuils et les inversions. Les deux séries d’ordre comparent chaque paire une fois. Le coût croît comme le carré du nombre d’actes. Pour vérifier les cas limites et les principaux résultats, utiliser `python -m pytest tests/test_mesurer_visas.py` dans l’environnement de test du projet.

## Provenance et unités

Source des tables dérivées, Direction de l’information légale et administrative (DILA), [fonds JORF, édition Lois et décrets](https://www.data.gouv.fr/datasets/jorf-les-donnees-de-l-edition-lois-et-decrets-du-journal-officiel), [répertoire de diffusion](https://echanges.dila.gouv.fr/OPENDATA/JORF/). Les exclusions de diffusion du fonds s’appliquent. Les tables omettent les noms des personnes et les corps des actes. Pour retrouver un acte, ajouter son identifiant à `https://www.legifrance.gouv.fr/jorf/id/`. Les [numéros du 19 novembre](https://www.legifrance.gouv.fr/eli/jo/2026/11/19/0270) et [du 28 novembre](https://www.legifrance.gouv.fr/eli/jo/2026/11/28/0278) donnent deux contrôles ponctuels des volumes, respectivement 148 et 100 références.

| Fichier | Lecture |
| --- | --- |
| [lots.txt](lots.txt) et [empreintes.csv](empreintes.csv) | Ordre des 71 lots du 14 novembre au 19 décembre, empreinte SHA-256 de chaque archive DILA et nombre de pièces extraites. |
| [sommaires.csv](sommaires.csv) | Numéro sur quatre chiffres, identifiant du conteneur, jour de publication, nombre de liens et nombre d’apparitions du conteneur. |
| [textes.csv](textes.csv) | Une ligne par référence, numéro, rang DILA, identifiant, nature, date du texte, présence de contenu dans VISAS (1 ou 0), nombre d’apparitions de la version XML. Une cellule vide indique un champ absent ou vide. |
| [citations.csv](citations.csv) | Une ligne par couple. La colonne dates sépare les clauses par une barre verticale, les dates distinctes dans une clause par une virgule. Le signe ? désigne une clause indéterminée. La colonne suivi signale la formule « ont décidé de suivre » dans les visas de l’acte. |
| [variations.csv](variations.csv) | Identifiants présents dans une seule des deux listes comparées, version antérieure et dernière version du sommaire. |
| [hors_sommaires.csv](hors_sommaires.csv) | Textes datés dans la période et absents des derniers sommaires, cinq directives européennes et deux rapports. |

Les identifiants sont des chaînes de caractères. La dernière apparition prévaut. Parmi les 1 536 actes, 1 282 apparaissent plusieurs fois. Le contrôle compare nature, date du texte, date de publication et visas après normalisation des espaces lorsque plusieurs versions sont disponibles. La nature du fichier XML prime sur le titre, y compris pour les sept références de nature vide. Le [rectificatif](https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000055194796) en fournit un exemple. Un champ VISAS vide indique seulement une absence de contenu à cet emplacement.

## Décisions de codage après fixation du plan

Le [programme d’extraction](../../scripts/extraire_visas.py) recherche des dénominations ou sigles délimités, après normalisation des accents et de la ponctuation. Il retient les clauses introduites par « Vu » qui mentionnent un organisme et le mot « avis ». Une saisine seule déclenche un examen si aucune clause admissible ne correspond à cet organisme. Une rédaction atypique, une abréviation inconnue ou une date relative à une autre pièce dans la même clause constituent des sources d’erreur. Le contrôle automatisé couvre les correspondances structurelles. La sensibilité et la précision de la lecture des visas appellent une validation humaine indépendante.

Le plan désignait les organismes. La liste des formes a été établie sur les textes. Elle inclut les deux graphies du nom du CNEN et deux [commissions de la HAS](https://www.has-sante.fr/jcms/c_412227/fr/organisation-de-la-has), la commission de la transparence (CT) et la Commission nationale d’évaluation des dispositifs médicaux et des technologies de santé (CNEDiMTS). Le code direct désigne une mention hors de ces deux formations. Dans le [visa du CNEN du texte 55111542](https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000055111542), l’année 2026 est commune au 2 et au 23 juillet. Les résultats par formation, la formule de suivi, les seuils autres que trente jours et les bornes sur les médianes sont exploratoires.

## Repartir des pièces XML

Dans un répertoire neuf et tant que les lots sont diffusés, lancer les commandes ci-dessous. Le téléchargement conserve les archives compressées. Prévoir plusieurs gigaoctets disponibles. À partir d’une copie conservée de sources.zip, commencer à la deuxième commande en adaptant son chemin.

```sh
set -eu
python -m scripts.collecter_sommaires_jorf collecte
python -m scripts.extraire_visas collecte/sources.zip verification
for table in donnees/jorf/*.csv
do
    cmp "$table" "verification/$(basename "$table")"
done
```

L’empreinte SHA-256 de la copie de travail de sources.zip est `c1c83cfe999f1de84ced8242e1bbf0fdefb679ae4aaf4dd7b0cac4a234c643a4`. Une nouvelle compression change des métadonnées. Comparer les empreintes des lots et les six tables. Les empreintes de lots sont calculées à la collecte, puis reprises de l’inventaire lors de l’extraction. L’archive temporaire de la collecte et les lots en ligne ont une durée de disponibilité limitée. Les tables suffisent pour recalculer les résultats. Le contrôle intégral de l’extraction exige les pièces d’origine.
