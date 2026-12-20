# Comment mesurer les financements publics versés aux associations ?

Pour l’exercice 2024, le ministère des Sports, de la Jeunesse et de la Vie associative déclare **334,25 millions d’euros** de participation en faveur des associations. Ce montant figure à la [page 28 de l’annexe au projet de loi de finances pour 2026](https://www.budget.gouv.fr/documentation/file-download/31474#page=28).

| Programme | Montant en millions d’euros |
| --- | ---: |
| 163 · Jeunesse et vie associative | 216,00 |
| 219 · Sport | 58,30 |
| 350 · Jeux olympiques et paralympiques 2024 | 59,95 |
| Total du périmètre ministériel indiqué | 334,25 |

Une extraction limitée au programme 163 laisserait de côté 118,25 millions d’euros sur ce périmètre. Ce calcul illustre le rôle de la nomenclature budgétaire. Il porte sur les montants publiés par un ministère pour un exercice.

La [notice de la liste électronique, page 33](https://www.budget.gouv.fr/documentation/file-download/31474#page=33) appelle une deuxième précaution. Les paiements recensés couvrent aussi des prestations de services. L’association qui reçoit le paiement peut en reverser une partie. Il faut donc distinguer le type de dépense et le bénéficiaire final avant de calculer un total de subventions.

## Comment vérifier un versement ?

Commencer par un exercice clos et une association identifiée. Relever son numéro au Répertoire national des associations, le numéro Siren de la personne morale et le numéro Siret de chaque établissement concerné. Vérifier les changements de périmètre avant d’attribuer plusieurs paiements au même bénéficiaire.

| Question | Pièce à examiner | Limite de lecture |
| --- | --- | --- |
| Quels financeurs figurent dans les données ? | [Périmètre de Data.Subvention](https://dashboard.entreprise.api.gouv.fr/catalogue/data_subvention/subventions) et [origine des données](https://datasubvention.beta.gouv.fr/nos-donnees/) | La couverture des demandes et celle des paiements se mesurent séparément. |
| Quelles opérations sont accessibles ? | [Conditions d’accès](https://datasubvention.beta.gouv.fr/api/) et [spécification de l’interface](https://api.datasubvention.beta.gouv.fr/docs/) | Distinguer une information absente d’un champ réservé à certains utilisateurs. |
| Que comptabilise le bénéficiaire ? | [Comptes annuels des associations](https://www.data.gouv.fr/dataservices/api-annonces-officielles-et-comptes-annuels-des-associations) et annexes de l’exercice | Examiner la date de rattachement comptable et les éventuels reversements. |
| Quel service a été rendu ? | Convention, rapport d’activité et justificatif de réalisation | Le versement établit un flux financier. Le nombre de bénéficiaires et la qualité du service se vérifient sur pièces. |

Pour chaque écart, conserver la valeur d’origine, la source, la règle de rapprochement et l’explication proposée. Tester aussi des paires d’établissements homonymes et des conventions à versements fractionnés. Une convention payée en trois fois doit compter une seule fois dans le nombre de conventions et trois fois dans le nombre de paiements.

## Protocole de rapprochement

1. Choisir **un exercice clos et un petit périmètre de programmes**, justifiés avant extraction.
2. Établir un dictionnaire : identifiant de l'association, programme, année d'engagement, année de paiement, instrument juridique, catégorie de bénéficiaire, champ et source.
3. Séparer les **autorisations d'engagement, crédits de paiement, versements constatés et dépenses fiscales**. Documenter les conventions d'année et les décaissements pluriannuels.
4. Comparer, sur le même champ défini, la liste électronique du jaune, les agrégats budgétaires et les versements accessibles dans Data.Subvention. Conserver les écarts non expliqués.
5. Analyser les ambiguïtés de nomenclature, doublons, identifiants absents, flux intermédiés et différences entre personnes morales et établissements.
6. Produire une table de couverture et une note de reproductibilité. **Aucun total national n'est calculé dans la présente note**.

### Protocole de comparabilité statistique

Pour chaque indicateur, enregistrer : producteur, population-cible, unité, règle d'inclusion, période, base de sondage, plan, collecte, taille échantillon, taux de réponse, pondération, définition exacte de la variable, mode de traitement des atypiques, mesure d'incertitude, granularité géographique et conditions de réutilisation.

**Tests préalables** : comparabilité des définitions ; adéquation des poids ; couverture des petites associations non employeuses ; stabilité dans le temps ; précision des sous-domaines région × secteur ; sélection de participation ; disponibilité de résultats négatifs. Un accord institutionnel sur les indicateurs ne remplace ni leur validation ni l'évaluation de précision.

## Questions encore ouvertes

- Qui possède les variables, métadonnées et droits permettant des comparaisons réelles ?
- Quelles différences d'estimations s'expliquent entièrement par le champ ou la période, et lesquelles proviennent de propriétés statistiques ?
- La réutilisation des données administratives réduit-elle réellement le coût de collecte sans dégrader la couverture ?
- Quel intervalle de précision est acceptable pour un baromètre régional ou sectoriel annuel ?
- Existe-t-il une capacité publique déjà mobilisable pour la synthèse budgétaire, l'harmonisation et la revue des enquêtes ?
- Quel résultat opérationnel un organisme utiliserait-il réellement, à quelle date, avec quelles ressources ?

## Critère de décision

Pour une même association, relier la décision, les versements et le service rendu. Vérifier les changements d’établissement et les paiements fractionnés. Comparer les résultats aux informations disponibles dans [Data.Subvention](https://datasubvention.beta.gouv.fr/nos-donnees/). Distinguer une information absente des sources, un accès restreint et une erreur de rapprochement.

Le rapprochement proposé reste à effectuer. Le contrôle arithmétique des montants publiés porte uniquement sur la cohérence du tableau.

## Instruments pour l’étude de la vie associative

| Dispositif | Unité / champ vérifié | Cadence / territoire | Méthode et sources publiques | Limites à instruire |
| --- | --- | --- | --- | --- |
| Insee, enquête Associations 2024 | Associations / unités légales ; 42 000 unités tirées, dont 14 018 employeuses et 27 982 non employeuses | Collecte 18/09/2025–31/01/2026 sur l'exercice 2024 ; plan intégrant la région du siège | Tirage aléatoire systématique stratifié à partir de Sirene, RNA et registre Alsace-Moselle ; allocation de Bethel avec contraintes de précision locale ; apurement, winsorisation et indicateurs de précision | Taux de réponse effectif, coefficients de pondération et précision des sous-domaines à obtenir ; comparabilité avec vague précédente à établir |
| INJEP, PARAD 2026 | **Personnes**, participation associative, bénévolat et dons ; population différente de celle de l'enquête Insee auprès des associations | Collecte annoncée avril–juillet 2026, 30 000 personnes ; résultats 2026 non vérifiés ici | Enquête statistique reconnue d'intérêt général et de qualité statistique ; précédent ENEAD 2021 | Champ d'âge, définitions, non-réponse, indicateurs et rapprochements possibles à vérifier avant comparaison des totaux |
| Recherches & Solidarités | Études annuelles de la vie associative, des créations, emplois, bénévolat, et panoramas régionaux | Publication annuelle ; panoramas régionaux publiés en octobre 2026 | Synthèses mêlant sources officielles et enquêtes ; édition nationale 2026 publiée | Décomposer chaque indicateur par source, champ, date et stratégie d'estimation ; ne pas assimiler chaque publication à un échantillon unique |
| RNMA, Observatoires locaux de la vie associative (OLVA) | Associations d'un territoire interrogées localement | Campagne 2026–2027 ; enquêtes coordonnées sur plusieurs territoires | Enquête de proximité, analyse et interprétation collective ; nettoyage et analyse accompagnés par le RNMA | Frames locaux, couverture effective, auto-sélection, effectifs utiles, variance et règles d'agrégation nationale à qualifier |
| Mouvement associatif / Dauphine–PSL, têtes de réseau | Réseaux associatifs et associations membres | Édition initiale 2023, deuxième enquête ouverte en octobre 2026 | Questionnaire de recherche sur les fonctions, transformations, financement et relations avec les pouvoirs publics | Résultats de 2026, échantillon, instruments et comparabilité non encore vérifiés ; ce n'est pas une enquête nationale de l'ensemble des associations |
| F3E / Mouvement associatif / Fonda, NOURA | Expérimentations et communauté de pratiques d'évaluation associative | Programme 2025–2026 ; séminaire septembre 2026 | Outil d'auto-évaluation de l'utilité sociale, échanges praticiens–chercheurs, fiches pratiques | Objectif différent d'une estimation nationale ; protocoles et résultats de l'expérimentation à examiner avant de proposer un instrument nouveau |
| Insee / Cnis, concertation statistique | Besoins des utilisateurs et statistiques structurelles | Avis de moyen terme 2024–2028 ; rythme quinquennal recommandé antérieurement | Cadre public de concertation et suivi de l'enquête Associations | Examiner les organes existants avant de proposer une instance supplémentaire |

## Références du relevé documentaire du 6 novembre 2026

1. Insee, traitement statistique de l'enquête Associations 2024 : https://www.insee.fr/fr/metadonnees/source/operation/s2229/processus-statistique
2. Insee, pertinence et avis Cnis : https://www.insee.fr/fr/metadonnees/source/operation/s2229/pertinence
3. Insee, présentation statistique : https://www.insee.fr/fr/metadonnees/source/operation/s2229/presentation
4. INJEP, PARAD 2026 : https://www.parad.injep.fr/
5. Recherches & Solidarités, *La France associative en mouvement* 2026 : https://recherches-solidarites.org/blog/2026/10/12/la-france-associative-en-mouvement-2026/
6. RNMA, OLVA et campagne 2026–2027 : https://www.rnma.fr/actions/observatoires-locaux-vie-associative/
7. Le Mouvement associatif / Dauphine–PSL, enquête têtes de réseau, 14/10/2026 : https://lemouvementassociatif.org/enjeux-et-mutations-des-tetes-de-reseau-associatives-participez-a-la-deuxieme-edition-de-lenquete/
8. F3E, restitution du séminaire NOURA, 23/10/2026 : https://reseauf3e.org/revivez-seminaire-noura-2026/
9. IGF–IGÉSR, revue des dépenses : https://www.igf.finances.gouv.fr/igf/accueil/nos-activites-1/rapports-de-mission/revue-des-depenses-publiques-en.html
10. IGF–IGÉSR, rapport complet : https://www.igf.finances.gouv.fr/files/live/sites/igf/files/contributed/Rapports%20de%20mission/2025/2025-E-002-04%20Subventions%20associations.pdf
11. Direction du Budget, annexe PLF 2026 : https://www.budget.gouv.fr/documentation/file-download/31474
12. Data.Subvention, inventaire des sources : https://datasubvention.beta.gouv.fr/nos-donnees/
13. Data.Subvention, distinctions des flux : https://datasubvention.beta.gouv.fr/article-source-de-donnees-datasubvention/
