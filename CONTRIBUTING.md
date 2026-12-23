# Contribuer à Frontière

Une date corrigée, une pièce qui contredit une conclusion ou un calcul que vous ne parvenez pas à reproduire peuvent conduire à réviser une étude. Il est possible de signaler le problème sans modifier le code.

| Votre constat | Où le déposer |
| --- | --- |
| Une observation est inexacte, incomplète ou mal interprétée | [Correction scientifique](https://github.com/fraware/frontiere-interet-public/issues/new?template=resultat.yml) |
| Une définition ou une méthode manque de précision | [Documentation ou méthode](https://github.com/fraware/frontiere-interet-public/issues/new?template=documentation.yml) |
| Une commande échoue ou une visualisation affiche une valeur inattendue | [Anomalie logicielle](https://github.com/fraware/frontiere-interet-public/issues/new?template=bug.yml) |

Pour un problème sensible, suivre la [procédure de sécurité](SECURITE.md). Ne publier aucun secret, document à diffusion restreinte, renseignement personnel confidentiel ou dossier individuel.

## Documenter une correction

Indiquer l’étude, la version, l’identifiant de l’observation et le passage concerné. Joindre l’adresse de la pièce publique, son auteur, sa date et la page ou le paragraphe pertinent. Expliquer ce qui changerait dans le résultat si la correction était retenue.

Par exemple, une pièce établissant qu’un logiciel a été déployé en octobre ne suffit pas à dater la première facture émise sans assistance. Un relevé de traitement daté, qui précise les interventions de chacun, permettrait de réexaminer cette conclusion. Le [dossier de facturation](https://frontiere-observatoire-public.onrender.com/trajectoires.html#cas=FAC) distingue ces étapes.

Conserver la précision de la source, les résultats négatifs et les observations contradictoires. Séparer les faits des interprétations et des exemples fictifs. Une correction qui modifie un dénominateur, une durée ou une conclusion doit laisser une trace dans l’[historique](CHANGELOG.md). Les pièces réservées à une évaluation en aveugle restent hors du dépôt public et hors de portée des évaluateurs concernés.

## Proposer une modification

Partir de la branche principale et regrouper les changements qui répondent à la même question. Pour un calcul, fournir le résultat avant et après correction. Pour le logiciel, décrire le comportement observé, celui attendu et le test qui les distingue.

Avec Python 3.11 ou 3.12, depuis la racine du dépôt, préparer un environnement isolé et exécuter les contrôles.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m compileall -q app scripts tests
python -m pytest
```

Sous PowerShell, remplacer la ligne d’activation par `.\.venv\Scripts\Activate.ps1`. Les [procédures de reproduction](docs/REPRODUCTIBILITE.md) précisent les commandes par étude. Les [contrôles automatiques](.github/workflows/ci.yml) couvrent aussi la construction des index et les essais dans Chromium.

Pour les pages autonomes, modifier le modèle dans `capacites/`, puis reconstruire la page correspondante. Vérifier les fichiers produits et les données JSON. Pour un nouveau document de recherche, ajouter une entrée au [répertoire](docs/INDEX.md). Suivre les [principes de rédaction](docs/PRINCIPES_REDACTION.md) et les [définitions communes](docs/REPERES_DE_LECTURE.md).

## Droits et relecture

Signaler les reprises de tiers. Pour les données, joindre la fiche du producteur, la date d’extraction et les conditions applicables. Le code original relève d’Apache-2.0 et les textes originaux de CC BY 4.0. Les [conditions de réutilisation](REUTILISATION.md) précisent le périmètre de chaque licence.

La relecture examine séparément l’exactitude du calcul, la portée des pièces, la méthode, la sécurité et la clarté du texte. Un test réussi garantit uniquement le comportement qu’il contrôle.
