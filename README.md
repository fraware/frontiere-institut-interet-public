# Frontière

Institut pour l’intérêt public · Capacités scientifiques et techniques des administrations françaises

[Observatoire](https://frontiere-observatoire-public.onrender.com/) · [Atlas hors ligne](atlas/README.md) · [Guide de lecture](docs/README.md) · [Reproduire les résultats](docs/REPRODUCTIBILITE.md) · [Contribuer](CONTRIBUTING.md)

## Qui sait encore faire ?

En octobre 2011, Eau de Paris achève de déployer son logiciel de facturation. La régie peut facturer les abonnés des deux rives. Pour connaître leur consommation, elle dépend encore des systèmes de télérelève des anciens délégataires.

Quelle date retenir pour la reprise du service ? Le dossier de [facturation](https://frontiere-observatoire-public.onrender.com/trajectoires.html#cas=FAC) permet de dater les mises en service. Celui des [compteurs](https://frontiere-observatoire-public.onrender.com/trajectoires.html#cas=TEL) montre pourquoi ces dates ne suffisent pas à établir que la régie pouvait traiter seule une facture de bout en bout.

**[Lire l’enquête](https://frontiere-observatoire-public.onrender.com/releve.html)** · [Consulter les pièces citées](capacites/releve/README.md) · [Comparer les suites d’une rupture](https://frontiere-observatoire-public.onrender.com/suivi.html)

## Ce que les sources permettent de suivre

L’étude réunit **145 observations sur 50 tâches publiques**, de 2000 à 2026. Pour savoir si une compétence persiste, il faut d’abord pouvoir dater deux faits concernant la même tâche. Une date de rapport ou un jalon prévu ne suffit pas.

[![Sur 50 tâches comportant deux périodes disjointes, 34 présentent deux faits datés, 13 sont documentées par deux pièces principales distinctes et 8 par deux producteurs distincts.](atlas/couverture.svg)](https://frontiere-observatoire-public.onrender.com/trajectoires.html#seuil=producteurs&cas=FAC)

Chaque colonne représente une tâche. Sur les 34 tâches pour lesquelles deux faits sont datés sur des périodes disjointes, 13 sont documentées par deux pièces principales distinctes. Dans **huit dossiers**, ces pièces proviennent de deux producteurs différents. Les critères portent sur la même paire de faits.

Deux organismes peuvent reprendre le même témoignage. Ce décompte renseigne sur les sources disponibles. Il ne permet pas de dire combien d’équipes sauraient travailler seules.

[Examiner les 50 dossiers](https://frontiere-observatoire-public.onrender.com/trajectoires.html) · [Méthode et limites](capacites/panel/README.md) · [Calcul de la figure](scripts/figure_couverture.py)

## Études et données

| Objet de l’étude | Résultats | Sources et méthode |
| --- | --- | --- |
| Transmission des compétences | [Onze dossiers examinés](capacites/releve/README.md) | [Registre vierge](capacites/releve/registre_vierge.json) |
| Devenir des services après une rupture | [Suivi à 3, 6, 12 et 24 mois](capacites/suivi/README.md) | [39 épisodes](capacites/suivi/episodes.csv) |
| Recours à une expertise | [Dix chronologies et 45 événements](docs/CHRONOLOGIES.md) | [Passages des sources](donnees/passages_sources_evenements_v6.json) |
| Avis et décisions publiques | [1 536 actes du Journal officiel](docs/DELAIS_AVIS_JORF.md) | [Tables et provenance](donnees/jorf/README.md) |
| Recherche d’une compétence | [Annuaire et rattachements](institutionnel/README.md) | [Archives interrogeables](https://frontiere-observatoire-public.onrender.com/recherche-etendue.html) |

Le simulateur de relève utilise des scénarios fictifs. Les 45 événements des dix chronologies ont fait l’objet d’une première lecture documentaire. La [relecture humaine indépendante](evaluation/PROTOCOLE_RELECTURE_SOURCES_HISTORIQUES_V1.md) reste à conduire.

<details>
<summary>Couverture de l’annuaire et du référentiel géographique</summary>

Ces chiffres décrivent les fichiers intégrés. La disponibilité des équipes doit être vérifiée auprès des organismes.

<!-- FRONTIERE:ETAT_REFERENTIEL:DEBUT -->
| Couverture institutionnelle | État |
| --- | ---: |
| Enregistrements de l’Annuaire de l’administration couverts | 93 769 / 93 769 |
| Services issus du Référentiel de l’organisation administrative de l’État | 7 915 |
| Services et guichets locaux issus de l’Annuaire | 85 854 |
| Relations hiérarchiques résolues dans l’organisation de l’État | 8 091 |
| Relations hiérarchiques résolues parmi les services locaux | 4 134 |
| Unités territoriales issues du Code officiel géographique 2026 | 40 345 |
| Relations entre unités territoriales | 150 421 |
| Références de l’Annuaire reliées à une unité territoriale actuelle | 305 400 / 305 407 |
| Références territoriales anciennes expliquées par l’historique officiel | 7 / 7 |
<!-- FRONTIERE:ETAT_REFERENTIEL:FIN -->

</details>

## Reproduire les résultats

Depuis la racine du dépôt, ces commandes utilisent uniquement la bibliothèque standard de Python 3.11 ou 3.12. La première écrit le bilan dans un fichier local. La seconde reconstruit la figure ci-dessus.

```bash
python -m scripts.panel > bilan-trajectoires.json
python -m scripts.figure_couverture
```

[Reconstituer les quatre explorations](docs/REPRODUCTIBILITE.md#capacités-publiques) · [Vérifier les chronologies](docs/REPRODUCTIBILITE.md#chronologies) · [Reproduire l’étude du Journal officiel](docs/REPRODUCTIBILITE.md#journal-officiel)

## Citer et contribuer

Pour citer une observation, indiquer son identifiant, la pièce et le passage retenu. Pour une figure, préciser aussi les filtres appliqués. L’[édition du 23 décembre 2026](https://github.com/fraware/frontiere-interet-public/releases/tag/atlas-2026-12-23) réunit les quatre explorations. La [citation du logiciel](CITATION.cff) concerne la version 0.6.0.

[Signaler une correction scientifique](https://github.com/fraware/frontiere-interet-public/issues/new?template=resultat.yml) · [Contribuer](CONTRIBUTING.md) · [Sécurité](SECURITE.md) · [Historique](CHANGELOG.md) · [Contrôles automatiques](https://github.com/fraware/frontiere-interet-public/actions/workflows/ci.yml)

Le code original est sous [Apache-2.0](LICENSE) et les textes originaux sous [CC BY 4.0](LICENSES/CC-BY-4.0.txt). Les [conditions de réutilisation des données et des contenus tiers](REUTILISATION.md) dépendent des sources.

---

**Répertoire** · [Recherche](docs/INDEX.md#recherche) · [Méthodes](docs/INDEX.md#méthodes) · [Résultats](docs/INDEX.md#résultats) · [Données](docs/INDEX.md#données) · [Logiciel](docs/INDEX.md#logiciel) · [Reproduction](docs/INDEX.md#reproduction)
