# Frontière en six figures

Pourquoi l’arrêté du 5 novembre est-il paru avant celui du 4 ? À quelle fréquence l’ordre s’inverse-t-il ? Ces deux questions ouvrent une enquête sur les dates que l’administration rend publiques. Chaque figure renvoie aux données utilisées pour la construire.

[Deux arrêtés](#01) · [Les inversions](#02) · [Les visas](#03) · [La médiane](#04) · [Les chronologies](#05) · [L’annuaire](#06)

<a id="01"></a>
## 01 · Quel arrêté a-t-on découvert en premier ?

![L’arrêté du 4 novembre paraît le 10 décembre et celui du 5 novembre paraît le 17 novembre.](paire.svg)

[Image haute définition](png/paire.png) · [Dessin vectoriel](paire.svg) · [Arrêté du 4 novembre](https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000055223386) · [Arrêté du 5 novembre](https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000055094916)

Le premier arrêté attend 36 jours avant sa publication, le second 12. La différence de 24 jours absorbe le jour qui sépare les deux actes et renverse leur ordre de 23 jours. Cet écart est le maximum observé parmi les paires inversées à un jour d’intervalle. Plusieurs paires l’atteignent. Le rapprochement porte sur le calendrier seul et laisse les motifs des délais ouverts.

<a id="02"></a>
## 02 · À quelle fréquence la publication inverse-t-elle l’ordre des actes ?

![À un jour d’écart, 18 334 paires sur 56 800 paraissent dans l’ordre inverse.](ordre.svg)

[Image haute définition](png/ordre.png) · [Dessin vectoriel](ordre.svg) · [Table des actes](../donnees/jorf/textes.csv) · [Dates des numéros](../donnees/jorf/sommaires.csv) · [Étude](../docs/DELAIS_AVIS_JORF.md)

Le dénominateur change la réponse. Sur les 65 949 paires à un jour d’écart, 9 149 paraissent le même jour. Les 18 334 inversions représentent **27,8 % de toutes ces paires** et **32,3 % de celles que l’on peut ordonner par publication**.

| Écart des dates d’acte | Ordre conservé | Parution simultanée | Ordre inversé |
| --- | ---: | ---: | ---: |
| 1 jour | 38 466 | 9 149 | 18 334 |
| 2 à 3 jours | 73 843 | 9 221 | 24 915 |
| 4 à 7 jours | 184 416 | 13 576 | 36 758 |
| 8 à 14 jours | 285 547 | 6 744 | 29 095 |
| 15 à 28 jours | 297 472 | 3 765 | 17 202 |
| 29 jours ou plus | 66 494 | 2 307 | 15 406 |

Pourquoi la part remonte-t-elle dans la dernière ligne ? Les publications s’étendent sur 27 jours d’écart au maximum. Deux actes espacés de 29 jours ou plus entrent donc ensemble dans cette fenêtre uniquement si le plus ancien a attendu davantage pour paraître. La sélection favorise mécaniquement des calendriers différents. Pour isoler cet effet, il faudrait suivre des actes sélectionnés selon leur date d’adoption jusqu’à leur publication.

Le regroupement par écart est exploratoire. Les 46 170 paires d’actes du même jour sont hors tableau. Chaque acte intervient dans plusieurs paires. Ces proportions décrivent les quatre semaines étudiées et ne constituent pas une estimation annuelle.

<a id="03"></a>
## 03 · Où apparaissent les avis dans le Journal officiel ?

![91 des 1 536 décrets et arrêtés comportent une citation repérée dans les visas.](actes.svg)

[Image haute définition](png/actes.png) · [Dessin vectoriel](actes.svg) · [Citations](../donnees/jorf/citations.csv) · [Protocole](../donnees/jorf/PROTOCOLE.md)

Les carrés suivent l’ordre des numéros puis le rang des actes. Chaque ligne contient 64 actes. Une ligne peut donc traverser plusieurs numéros. Les groupes de carrés voisins invitent à examiner les publications en série. Les six organismes recherchés sont la HAS, l’Anses, la CNIL, la CRE, l’Arcep et le CNEN. Le [décret qui cite deux organismes](https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000055241874) explique le passage de 91 actes à 92 couples. La relecture humaine indépendante des inclusions et exclusions reste à conduire.

<a id="04"></a>
## 04 · Quelle médiane publier quand des dates manquent ?

![La médiane des 64 couples complets est de 178,5 jours. Les 92 couples autorisent des médianes de 79 à 210 jours.](mediane.svg)

[Image haute définition](png/mediane.png) · [Dessin vectoriel](mediane.svg) · [Hypothèses et démonstration](../docs/DELAIS_AVIS_JORF.md) · [Calcul](../scripts/mesurer_visas.py)

Les 28 couples incomplets relèvent tous de la commission de la transparence. Pour huit d’entre eux, au moins une date connue limite l’ancienneté du dernier avis. Les vingt autres ont uniquement des mentions non datées. Les hachures indiquent les médianes compatibles avec le modèle où les dates manquantes varient librement sous la contrainte d’antériorité. Elles expriment une incertitude sur les observations, distincte de celle d’un intervalle de confiance.

<a id="05"></a>
## 05 · De quelle précision dispose-t-on pour dater une intervention ?

![Dix dossiers, 16 événements au jour près, 14 au mois, 13 à l’année et deux intervalles.](chronologies.svg)

[Image haute définition](png/chronologies.png) · [Dessin vectoriel](chronologies.svg) · [Les dix chronologies](../docs/CHRONOLOGIES.md) · [Dates](../donnees/chronologies_v9.json)

L’ordre des symboles reprend celui des événements dans chaque dossier. Le premier fait de [France compétences](../docs/CHRONOLOGIES.md#s001) est situé en octobre 2024. Le témoignage est daté du 3 avril 2025. Fixer arbitrairement la première date au 1ᵉʳ octobre ajouterait une précision que la pièce laisse ouverte. La précision d’une date et le degré de vérification du fait sont deux propriétés distinctes.

<a id="06"></a>
## 06 · Connaître les coordonnées suffit-il à orienter une demande ?

![62 521 fiches sur 93 769 contiennent des coordonnées et un champ mission vide.](annuaire.svg)

[Image haute définition](png/annuaire.png) · [Dessin vectoriel](annuaire.svg) · [Fiches locales](../institutionnel/entites/locales) · [Organisation de l’État](../institutionnel/entites/roae)

Chaque fiche compte une fois. Le calcul vérifie simultanément la présence d’au moins une entrée de coordonnées et l’absence de mission renseignée après normalisation. Sur 93 769 fiches, 30 514 renseignent les deux champs et 734 les laissent tous deux vides. Les coordonnées incluent notamment adresses, téléphones et sites. Un intitulé ou une autre source renseigne parfois sur le service compétent. Pour mesurer la difficulté réelle d’orientation, il faudrait observer les demandes adressées, les redirections et les réponses.

## Reproduire et partager

Depuis la racine du dépôt, avec Python 3.11 ou 3.12, exécuter `python -m scripts.figures --verifier` pour comparer les dessins aux données. Pour reconstruire les planches et les images de 2 400 × 1 920 pixels dans un environnement dédié, utiliser les commandes suivantes.

```bash
python -m scripts.figures
python -m pip install playwright
python -m playwright install chromium
python -m scripts.exporter_figures
python -m pytest tests/test_figures.py
```

Le rendu matriciel dépend des polices et du navigateur. Les [empreintes](png/empreintes.json) associent chaque dessin à son export. Les contrôles recalculent les dessins, vérifient les empreintes des fichiers publiés et recoupent les effectifs par une seconde méthode.

Crédit suggéré pour les figures originales

> Matéo H. Petel, Frontière, « Frontière en six figures », [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Conserver le numéro de figure, la mention du producteur et le lien vers cette page. Indiquer les adaptations. Voir les [conditions de réutilisation](../REUTILISATION.md).
