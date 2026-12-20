# Corpus public de signaux

Ce dossier rassemble des situations documentées dans des sources publiques officielles afin d'identifier des cas susceptibles d'éclairer la mobilisation des capacités scientifiques et techniques dans l'action publique.

## Statuts documentaires

- **signal contextuel** : constat utile, mais insuffisant pour reconstruire un cas précis ;
- **cas partiel** : plusieurs éléments d'un cas sont connus, mais certaines étapes importantes manquent ;
- **cas solide** : le besoin, la capacité, la réponse ou l'obstacle et une partie de la chronologie sont suffisamment documentés pour une analyse détaillée.

Un signal n'est jamais transformé automatiquement en cas réel.

## Champs

Chaque entrée conserve :
- l'institution et la période ;
- le domaine ;
- la nature du signal ;
- le fait documenté ;
- la capacité concernée ;
- la réponse observée ;
- le niveau documentaire ;
- la présence ou non d'une solution connue ;
- la possibilité ou non de reconstruire une chronologie ;
- le caractère éventuel de contre-exemple ;
- la source officielle ;
- la priorité d'examen.

## Règles

1. Une même source peut soutenir plusieurs signaux distincts si les mécanismes observés diffèrent clairement.
2. Un chiffre ancien est conservé avec sa date et n'est jamais présenté comme une mesure actuelle.
3. Les constats généraux restent des signaux contextuels tant qu'un cas précis n'est pas identifié.
4. Les contre-exemples sont recherchés activement.
5. Une entrée doit être retirée ou corrigée si la source ne soutient pas directement le fait décrit.

## Fichiers de référence du 8 octobre 2026

| Fichier | Unité de lecture |
| --- | --- |
| [Signaux](signaux_publics_v1.json) | 50 situations repérées, dont 16 classées comme cas solides selon la grille documentaire |
| [Chronologies](chronologies_v9.json) | 45 événements répartis dans 10 dossiers |
| [Registre](registre_verification_evenements_v7.json) | Énoncé à vérifier et source candidate du signal |
| [Passages](passages_sources_evenements_v6.json) | Localisation du passage, point étayé et limite de la première lecture |

La [lecture par événement](../docs/CHRONOLOGIES.md) rapproche les fichiers par identifiant. La source candidate du signal et la pièce retenue pour un événement ont des fonctions distinctes.

## Historique des corrections

Les versions antérieures conservent les assertions originales. Le passage de 46 à 45 événements est détaillé dans le [rectificatif sur la sûreté nucléaire](NOTE_RECTIFICATION_ASNR_2026-10-08.md). Voir aussi les [autres corrections](../docs/REPRODUCTIBILITE.md).

## Vérification automatique de la filiation des chronologies

Le programme `python scripts/auditer_filiation_chronologies.py` compare les versions 3 à 9 de la série historique. Il contrôle les mêmes dix cas, la continuité des identifiants d'événements, les changements de dates et de formulations, les rectifications ajoutées, les fusions de doublons et les retraits explicitement motivés. Une modification d'une version précédente, une disparition d'événement non déclarée ou la suppression d'un motif de rectification provoquent une erreur.

Le rapport contient les nombres d'événements par version, les identifiants supprimés ou ajoutés, les cas modifiés et les empreintes de chaque fichier. Le contrôle est également exécuté lors des vérifications automatiques du dépôt. Il ne vérifie pas le contenu des sources officielles, ne produit aucun nouvel événement et ne se substitue pas à la double relecture indépendante.


## Études documentaires de chaînes décisionnelles universitaires

Le [registre public Strasbourg–Pau 2026](audit_decisions_universitaires_strasbourg_pau_2026_v1.json) décrit deux trajectoires historiques de pilotage des formations et contractualisation, avec six niveaux de preuve, de la source datée à l’attribution causale, des sources datées et des résultats explicitement inconnus. Il documente des actes administratifs et des pistes de vérification, sans représenter une base de résultats, une mesure causale ni un corpus d'entretiens. Son analyse est présentée dans [l'audit de la prospective et de la validité des indicateurs](../docs/AUDIT_INDICATEURS_PROSPECTIVE_DECISION_2026_11_07.md).
