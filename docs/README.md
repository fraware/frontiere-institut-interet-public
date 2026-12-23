# Guide de lecture

[Frontière](../README.md) · [Observatoire](https://frontiere-observatoire-public.onrender.com/) · [Répertoire complet](INDEX.md) · [Reproduction](REPRODUCTIBILITE.md)

## Suivre une compétence

Pour examiner la reprise de la facturation à Paris, commencer par les [neuf tâches de l’étude initiale](../capacites/README.md). Les [cinquante trajectoires](../capacites/panel/README.md) élargissent l’enquête aux départs de personnes clés, aux abandons et aux transferts. Le [suivi des ruptures](../capacites/suivi/README.md) indique ce qui reste observable après trois, six, douze et vingt-quatre mois.

Le [protocole de relève](../capacites/releve/README.md) propose des essais pour distinguer la transmission entre agents de la dépendance à un prestataire. Les exemples du [simulateur](https://frontiere-observatoire-public.onrender.com/releve.html#experience) sont fictifs.

## Choisir une date

Une administration autorise l’essai d’un outil de transcription. Combien de temps s’écoule avant que le premier compte rendu soit produit, puis avant que les agents gagnent du temps ? Les [onze délibérations locales](DELIBERATIONS_LOCALES.md) permettent d’examiner l’écart entre décision et usage.

| Question | Étude | Vérification |
| --- | --- | --- |
| Quand une compétence cesse-t-elle de manquer ? | [Dix chronologies](CHRONOLOGIES.md) | [Délais et preuves](DELAIS_ET_PREUVES.md) |
| Dans quel ordre les actes paraissent-ils ? | [Journal officiel](DELAIS_AVIS_JORF.md) | [Calculs et tables](../donnees/jorf/README.md) |
| Le choix de l’unité change-t-il la comparaison ? | [Poids des actes](../atlas/TEMPS.md) | [Recalculer sur les mêmes paires](https://frontiere-observatoire-public.onrender.com/atlas.html#vue=temps&mode=poids) |
| Que change une publication tardive ? | [Dix-sept avis de la Haute Autorité de santé](AVIS_ET_DECISIONS.md) | [Six figures et dénominateurs](../figures/README.md) |
| Comment identifier un besoin dans un marché ? | [Six études de cas](SIX_CAS_PILOTES_BOAMP_2026-10.md) | [Reconstituer les dossiers de 60 avis](REPRODUCTIBILITE.md#reconstituer-les-dossiers-de-lecture-de-60-avis) |

## Six parcours

| Parcours | Point de départ | Pour approfondir |
| --- | --- | --- |
| [Recherche](INDEX.md#recherche) | [Qu’est-ce qu’un besoin de compétence ?](PROTOCOLE_V1.1.md) | [Coopérations scientifiques](COOPERATIONS_SCIENTIFIQUES.md) |
| [Méthodes](INDEX.md#méthodes) | [Mesurer un délai](EXECUTION_TERRAIN_V1.md) | [Comparer deux démarches](EVALUATION_TECHNIQUE_V0.5.md) |
| [Résultats](INDEX.md#résultats) | [Lire les dix chronologies](CHRONOLOGIES.md) | [Examiner les corrections](ANALYSE_DELAIS_V10.md) |
| [Données](INDEX.md#données) | [Trouver une source](SOURCES.md) | [Sélectionner la version du corpus](../donnees/README.md) |
| [Logiciel](INDEX.md#logiciel) | [Comprendre l’architecture](ARCHITECTURE.md) | [Rechercher une compétence](RECHERCHE_CAPACITES_INSTITUTIONNELLES_V1.md) |
| [Reproduction](INDEX.md#reproduction) | [Refaire les contrôles](REPRODUCTIBILITE.md) | [Identifier les archives nécessaires](#archives-et-reproduction) |

## Comment examiner une conclusion

1. Relever l’identifiant du fait dans les [chronologies](CHRONOLOGIES.md) et ouvrir la pièce indiquée. Comparer la date du fait à celle de sa publication.
2. Examiner l’unité d’observation. Une offre concerne un poste, une attribution concerne un marché et une délibération consigne une décision. Le rattachement à une même mission demande une pièce commune ou un identifiant vérifié.
3. Rechercher une explication concurrente. Par exemple, une mission commencée tardivement peut tenir au délai de recrutement, à une autorisation ou à la disponibilité d’un équipement.
4. Préciser quelle observation ferait changer la conclusion. Pour la [transcription des réunions](FOXY.md), il faut compter le temps de correction et de validation dans les deux modalités comparées.

## Archives et reproduction

Le dépôt conserve les données nécessaires aux [contrôles des chronologies](REPRODUCTIBILITE.md#chronologies) et à la [reconstruction de l’index de commande publique](INDEX_INTEGRAL_BOAMP_DECP_SQLITE_V1.md). Utiliser une même révision pour les fichiers sources, les scripts et les tests.

Pour les délibérations, le [relevé du 14 octobre](../donnees/archives/deliberations_2026_10_14.json) contient onze lignes. La révision [8b4c6b0](https://github.com/fraware/frontiere-interet-public/tree/8b4c6b0b3ea8a9f42c3383052bcbf7c6baae73b6/institutionnel/deliberations_publiques) en contient douze. Les onze identifiants initiaux ont conservé la même empreinte de ligne. Pour sept d’entre eux, l’empreinte du fichier complet a changé. La comparaison porte sur les métadonnées enregistrées. La lecture des actes originaux reste distincte.

Le [registre des relevés d’octobre et novembre 2026](../donnees/archives/README.md) permet de retrouver les versions intermédiaires des catalogues et des fichiers de collecte.

Les [huit traitements sur les marchés publics](REPRODUCTIBILITE.md#rejouer-les-huit-traitements-sur-le-relevé-de-décembre) ont été réexécutés sur un relevé de décembre avec contrôle hors connexion.

Certaines études historiques s’appuient sur des fichiers temporaires de GitHub Actions. Au 20 décembre 2026, six exécutions ne présentent plus de fichiers téléchargeables dans leur inventaire.

| Étude | Exécutions sources |
| --- | --- |
| Échantillons et index des avis | [38260128904](https://github.com/fraware/frontiere-interet-public/actions/runs/38260128904), [38474330466](https://github.com/fraware/frontiere-interet-public/actions/runs/38474330466) |
| Acheteurs et chaînes documentaires | [38478573359](https://github.com/fraware/frontiere-interet-public/actions/runs/38478573359), [38480457531](https://github.com/fraware/frontiere-interet-public/actions/runs/38480457531) |
| Attributions et pièces de consultation | [38481650597](https://github.com/fraware/frontiere-interet-public/actions/runs/38481650597), [38486850694](https://github.com/fraware/frontiere-interet-public/actions/runs/38486850694) |

Pour reproduire ces calculs à l’identique, retrouver les fichiers d’origine et comparer leurs empreintes aux valeurs de référence. Une nouvelle collecte constitue une observation distincte. Les [archives mensuelles des avis](https://github.com/fraware/frontiere-interet-public/releases) ont leur propre périmètre.

[Répertoire complet](INDEX.md) · [Contribuer](../CONTRIBUTING.md) · [Retour au projet](../README.md)
