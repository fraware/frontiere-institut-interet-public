# Reproduire les résultats de Frontière

[Accueil](../README.md) · [Guide de lecture](README.md) · [Répertoire des méthodes](INDEX.md#méthodes)

Utiliser une même révision pour les sources et les programmes. Les commandes ci-dessous partent de la racine du dépôt. Les calculs sur les capacités publiques fonctionnent hors ligne avec la bibliothèque standard de Python 3.11 ou 3.12. Pour retrouver les résultats de l’édition du 23 décembre, commencer par cette copie.

```bash
git clone --depth 1 --branch atlas-2026-12-23 https://github.com/fraware/frontiere-interet-public.git
cd frontiere-interet-public
```

## Capacités publiques

```bash
python -m scripts.panel > bilan-trajectoires.json
python -m scripts.panel --html site_frontiere/trajectoires.html
python -m scripts.accueil
python -m scripts.suivi
python -m scripts.releve
python -m scripts.atlas --autonome Frontiere_Atlas_interactif.html
git diff --exit-code -- capacites site_frontiere
```

Le bilan porte sur 50 tâches, 145 observations et 70 pièces. Le suivi examine 39 épisodes de rupture. La dernière commande vérifie que les tables et les pages suivies par Git n’ont pas changé. Pour comparer le fichier HTML autonome, utiliser l’empreinte du même fichier dans [la publication de référence](https://github.com/fraware/frontiere-interet-public/releases/tag/atlas-2026-12-23).

La figure de couverture a été ajoutée au dépôt après la publication de l’atlas. Pour la reconstruire, utiliser la branche principale contenant [son programme](../scripts/figure_couverture.py) et exécuter `python -m scripts.figure_couverture`. Le résultat attendu est [la figure des quatre seuils](../atlas/couverture.svg). Les tâches restent dans la même colonne, classées par dernier seuil atteint puis par identifiant.

## Chronologies

```bash
python scripts/verifier_corpus_public.py
python scripts/verifier_passages_sources.py
python scripts/auditer_filiation_chronologies.py
python scripts/publier_chronologies.py --verifier
```

Ces contrôles vérifient les références, les localisations des passages, la filiation des versions et la concordance du document avec les données. L’[exemple de rectification](../donnees/NOTE_RECTIFICATION_ASNR_2026-10-08.md) montre comment conserver la trace d’une correction. La [relecture humaine indépendante](../evaluation/PROTOCOLE_RELECTURE_SOURCES_HISTORIQUES_V1.md) reste une opération distincte.

## Journal officiel

Pour reproduire la [mesure du délai entre avis et acte](DELAIS_AVIS_JORF.md), exécuter `python -m scripts.mesurer_visas > bilan.json`. Le [guide des six tables](../donnees/jorf/README.md) décrit le contrôle de l’extraction des pièces XML.

La version autonome [frontiere-jorf-0.6.0.zip](https://github.com/fraware/frontiere-interet-public/releases/download/v0.6.0/frontiere-jorf-0.6.0.zip) contient les tables, le protocole et le résultat de référence. Elle s’exécute directement avec `python frontiere-jorf-0.6.0.zip > bilan.json`.

## Environnement logiciel

Python 3.11 ou ultérieur est nécessaire pour le logiciel.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

Sous Windows, utiliser cette commande pour activer l’environnement dans PowerShell.

```powershell
.venv\Scripts\Activate.ps1
```

## Vérifications minimales

```bash
python -m compileall -q app scripts tests
pytest
```

La branche principale exécute ces vérifications sur Python 3.11 et 3.12 par GitHub Actions.

## Initialisation d’une démonstration

```bash
python scripts/initialiser_demonstration.py
python -m uvicorn app.main:app --host 127.0.0.1
```

Ouvrir [l’application locale](http://127.0.0.1:8000). Réserver son usage à la machine locale, avec des données publiques ou fictives. Consulter les [précautions de sécurité](../SECURITE.md). Les données de démonstration servent à vérifier le comportement du logiciel. Elles restent distinctes des observations empiriques.

## Reproductibilité du corpus

Les fichiers du répertoire `donnees/` conservent les observations, les chronologies, les analyses successives et les limites de preuve.

Une affirmation empirique importante doit pouvoir être reliée à une source publique identifiée. La précision de la donnée source est conservée : une année reste une année, un mois reste un mois, une estimation reste une estimation.

Les versions antérieures restent disponibles dans l’historique Git afin de reconstruire l’évolution de l’analyse. Les chronologies version 4 corrigent les attributions de dates IGN et France Compétences de la version 3 ; la version 5 apporte des précisions sourcées à Saint-Brieuc ; la version 6 fusionne deux paires de doublons Mayotte et stabilise les identifiants d'événement. Les sources primaires et motifs figurent dans `donnees/RECTIFICATIF_SOURCES_2026-10-08.md` et `donnees/NOTE_SOURCES_SAINT_BRIEUC_2026-10-08.md`.

### Contrôle automatisé du corpus public

Exécuter `python scripts/verifier_corpus_public.py` pour vérifier conjointement `donnees/signaux_publics_v1.json` et la collection active `donnees/chronologies_v9.json` (valeur par défaut du vérificateur au 8 octobre 2026). Le programme contrôle les identifiants, l'unicité des signaux, la couverture des chronologies, la présence de liens de sources et la cohérence entre les valeurs de date et leur degré de précision déclaré (année, mois, jour ou intervalle).

Le rapport distingue les événements possédant une référence propre de ceux qui n'en possèdent pas. **Une référence attachée au signal ne constitue pas une vérification autonome de chacun de ses événements.** Le contrôle structurel ne juge pas l'exactitude des sources et n'améliore pas artificiellement la précision temporelle. Les conclusions exigeant une validation factuelle restent soumises à une relecture documentaire.

Ce contrôle est également exécuté lors des vérifications automatiques du dépôt.

## Reproductibilité des évaluations

Les méthodes comparées reçoivent le même cas de départ et le même format de réponse.

Le jeu de développement sert à améliorer le système.

Le jeu réservé sert à mesurer la performance sur des cas séparés du développement. Les références du jeu réservé restent hors du dépôt public. Une empreinte cryptographique publique permet de vérifier que les références utilisées au moment de l’évaluation correspondent au fichier préparé auparavant.

Les réponses produites par un évaluateur doivent être figées avant ouverture des références.

## Séparation des rôles

Une évaluation indépendante exige qu’un évaluateur ne dispose pas des réponses historiques du cas avant de produire sa réponse.

Une personne ayant construit ou consulté les références peut contribuer à l’infrastructure d’évaluation, mais son propre résultat ne constitue pas une mesure indépendante sur ces cas.

## Mesure des délais

Le calcul `critical_path_minutes` additionne les durées des événements sur un graphe de dépendances à parent unique, dans lequel chaque parent est antérieur à son enfant dans la liste. Il renvoie une valeur inconnue si un événement est ouvert ou si la liste est vide ; il rejette les dates sans fuseau, les durées inversées et les dépendances mal formées. Même sur des données complètes, cette somme ne constitue pas à elle seule le délai calendaire observé : des événements dépendants peuvent se chevaucher.

La fonction `elapsed_span_minutes` mesure séparément le temps entre le premier début et la dernière fin pour un ensemble d'événements achevés. Elle conserve les périodes d'attente et ne compte pas deux fois des intervalles qui se chevauchent. Elle renvoie une valeur inconnue (`None`) si aucun événement n'est fourni ou si un événement reste ouvert ; les dates sans fuseau et les fins antérieures aux débuts sont rejetées.

Pour la recherche, les trois mesures suivantes doivent être conservées distinctement : temps de travail humain, somme des durées sur les dépendances et délai calendaire observé. Une mesure issue de la fonction calendaire ne démontre pas, à elle seule, que la première contribution utile a été atteinte : cette date doit être documentée séparément.

## Reproduction d’un résultat empirique

Pour reproduire une conclusion à partir d’un cas :

1. identifier le signal ou le cas concerné ;
2. retrouver la source primaire ou institutionnelle associée ;
3. vérifier la formulation exacte soutenue par cette source ;
4. reconstruire la chronologie avec son degré de précision ;
5. vérifier l’interprétation dans le document d’analyse correspondant ;
6. comparer avec la version Git utilisée pour la conclusion.

## Révisions et corrections

Une correction factuelle doit préciser :

- la formulation antérieure ;
- la nouvelle formulation ;
- la source qui justifie le changement ;
- l’effet éventuel sur les analyses dépendantes.

Une amélioration documentaire qui ne modifie aucune conclusion peut être traitée comme telle.

## Limites actuelles

Le dépôt permet de reproduire la structure logicielle, les données publiques enregistrées et les évaluations de développement.

Les cas prospectifs complets et les comparaisons indépendantes constituent encore des travaux à exécuter. Leur absence doit rester explicite dans toute présentation des résultats.

## Registre des passages sources

Le rapprochement courant des observations avec leurs pièces primaires est conservé dans `donnees/passages_sources_evenements_v6.json` ; les versions antérieures, depuis `passages_sources_evenements_v1.json`, restent disponibles pour reconstruire les corrections. Chaque fiche donne l'événement concerné, la source officielle, le passage localisé, la portée du constat et ses limites. Cette première lecture documentaire n'est pas une validation indépendante. Le contrôle exécutable `scripts/verifier_passages_sources.py` signale notamment les références croisées incohérentes ou les affirmations excessives d'indépendance, mais ne remplace pas la consultation effective des documents.

Pour reproduire les modifications Mayotte, conserver côte à côte les versions 5 et 6. Les correspondances entre identifiants supprimés et conservés figurent dans la propriété `fusions_doublons` et dans `donnees/NOTE_SOURCES_MAYOTTE_2026-10-08.md`. Le vérificateur du corpus contrôle ces correspondances et signale les dates journalières répétées. Les deux versions du registre de passages restent conservées, afin de distinguer une première lecture documentaire de sa éventuelle confirmation indépendante.

La version 7 des chronologies apporte une double datation explicite aux quatre constats de recrutement DGA : période approximative de 2023 et date d'enregistrement du rapport le 17 janvier 2024. Les anciens enregistrements restent intacts. L'analyse de provenance figure dans `donnees/NOTE_SOURCES_DGA_2026-10-08.md`. Les registres actifs sont `donnees/registre_verification_evenements_v5.json` et `donnees/passages_sources_evenements_v3.json`.

La version 8 des chronologies distingue la remise du rapport interministériel PFAS (15 avril 2026), la signature de la circulaire (27 avril) et les publications (28 et 29 avril). La note `donnees/NOTE_SOURCES_PFAS_2026-10-08.md` décrit le degré exact de provenance et les réserves causales. Le registre `donnees/passages_sources_evenements_v4.json` compte 29 premières lectures localisées sur 46 événements, à confirmer contradictoirement ; les versions précédentes ne sont pas réécrites.

### Quarante-cinq premières lectures et une observation restant à étayer

La collection intermédiaire `donnees/passages_sources_evenements_v5.json` conservait le même registre de 46 événements que `registre_verification_evenements_v6.json` ; la collection active après le retrait ASNR est la version 6, associée au registre 7. Seize passages supplémentaires ont été localisés dans des sources institutionnelles. L'événement encore sans passage suffisamment daté est explicitement consigné, avec leur justification, dans `donnees/ETAT_PREUVES_PAR_EVENEMENT_2026-10-08.md`. La commande `python scripts/verifier_passages_sources.py` vérifie la correspondance de cet identifiant et permet toujours de valider séparément la version 4 ; elle ne garantit pas que les sources citées soutiennent l'intégralité des interprétations.

### Correction de la temporalité ASNR

La version 9 retire de l'ensemble courant le constat S042-E04, daté de mai 2025 sans preuve suffisante d'exécution, tout en conservant son texte et sa date dans `retraits_evenements_non_confirmes`. Son origine parlementaire de février 2024 est documentée sous S042-E02. Les 45 événements actifs sont reproduits par `donnees/registre_verification_evenements_v7.json` et leur première lecture par `donnees/passages_sources_evenements_v6.json`. Voir `donnees/NOTE_RECTIFICATION_ASNR_2026-10-08.md`. Une couverture documentaire de 45 sur 45 ne représente pas 45 vérifications humaines indépendantes.


## Unité de compte des indicateurs empiriques

Les répartitions des recherches publiques et des résultats observés sont exprimées **par épisode réel**, en retenant la dernière observation enregistrée pour chaque dossier (ordre des identifiants de création). Les versions précédentes restent en base et ne sont pas supprimées. Un dossier dont la recherche passe de « capacité trouvée » à « aucune capacité pertinente trouvée après recherche suffisante » ne doit pas apparaître simultanément dans les deux catégories de la photographie actuelle.

Le tableau de bord conserve des compteurs distincts : `public_search_records` pour l'ensemble des recherches publiques enregistrées, `public_search_episodes` pour les dossiers concernés, `results` pour les enregistrements successifs de résultat et `result_episodes` pour les dossiers ayant au moins un résultat. Les chiffres descriptifs de l'écran d'accueil comptent les **épisodes**, jamais une multiplication silencieuse des révisions.

Dans la vue empirique, `r5` compte les **ressources distinctes** ayant fait l'objet d'au moins une découverte au stade final de mobilisation sur un épisode réel ; `r5_observations` compte l'ensemble de ces observations. Le stade final de mobilisation historique ne prouve pas que la ressource est toujours disponible aujourd'hui. La vue exclut les cas marqués comme artificiels, sans effacer leurs données d'essai.

Les catégories de résultats et d'obstacles dominants reflètent le dernier résultat déclaré par dossier, non une incidence nationale représentative. Les observations issues des dossiers réels ne sont pas suffisamment nombreuses pour produire une estimation causale de la valeur de FRONTIÈRE.

## Export des observations et absence de mesure

L'interface `/api/v1/research-export` utilise le format **0.3**. Pour chaque épisode réel admissible, elle retient la dernière recherche publique et le dernier résultat enregistrés selon leur identifiant de création. Elle publie les identifiants `public_search_record_id` et `result_record_id`, qui permettent de retrouver les enregistrements retenus dans l'instance source. Une observation absente est représentée par `null` : aucune recherche, aucun résultat ou durée encore inconnue ne doit être transformé en valeur nulle de temps.

La date de première contribution utile, lorsqu'elle est renseignée, est exportée dans `first_useful_contribution_at` sans compléter artificiellement une précision ou un fuseau horaire absent. La version 0.2 du format renvoyait une durée de zéro minute lorsque le dossier ne possédait aucun résultat ; elle ne doit pas être utilisée pour interpréter cette valeur comme une mesure expérimentale.

**Limite supplémentaire :** pour les résultats déjà présents, les champs de temps humains du modèle de données possèdent une valeur initiale numérique de zéro. Un zéro associé à un résultat enregistré n'est donc pas toujours distinguable d'une donnée jamais mesurée. Le changement de format corrige l'absence de résultat, sans requalifier automatiquement les zéros historiques internes au résultat. Une correction de ce second problème devra préserver les données et leur provenance au moyen d'une évolution du modèle.

## Contrôle public préalable au jeu réservé

Avant toute séance, exécuter `python scripts/verifier_prevol_jeu_reserve.py`. Ce programme vérifie la forme et la cohérence des dix questions H01–H10, la vacuité des modèles publics de réponse et la déclaration d'une empreinte SHA-256 des références privées. Le contrôle est également exécuté dans les vérifications automatiques et couvre des scénarios artificiels d'altération.

**Limite stricte :** l'empreinte de référence est contrôlée quant à son format, sans ouvrir le fichier privé auquel elle correspond. Une réussite ne prouve ni que le corrigé existe encore, ni qu'il concorde avec son empreinte, ni qu'une séance indépendante a eu lieu. Ces trois propriétés demandent des vérifications distinctes dans un environnement autorisé.

## Reconstituer les dossiers de lecture de 60 avis

Le [relevé du 20 décembre 2026](https://github.com/fraware/frontiere-interet-public/actions/runs/50650078631) conserve les deux tirages ordonnés de 36 et 24 avis. Les réponses proviennent d’une nouvelle consultation. Les empreintes des tirages fixent les identifiants et leur ordre. Les empreintes des réponses contrôlent leur intégrité au sein de ce relevé. La comparaison avec les octets d’octobre reste ouverte.

Depuis la racine du dépôt, avec le client GitHub authentifié et un répertoire temporaire privé, exécuter les commandes suivantes pendant la durée de conservation de l’index.

```bash
dossier=$(mktemp -d)
gh run download 50650078631 --name index-public-boamp-50650078631 --dir "$dossier/index"
python -m scripts.reprendre_relecture_boamp --index "$dossier/index" --sortie "$dossier/lecture"
```

Deux constructions locales à partir du même index ont produit des dossiers identiques, avec les empreintes SHA-256 suivantes.

| Objet | Empreinte |
| --- | --- |
| Archive normalisée des 64 fichiers | `7e50ab28e643caffb47be673d8dc7d3eecf52bbbaaf52e374fe3acad9703d76b` |
| Paquet commun | `9c9a64c693fe2f754152a317f0a3edc5512aaab323931a0820f47efa6179abd8` |

Conserver l’index extrait en accès restreint pour reproduire ce relevé après expiration. Pour une nouvelle observation, utiliser le dernier index réussi produit par une mise à jour de la branche principale. Consigner son numéro et les deux empreintes. Transmettre à chaque lecteur uniquement son sous-dossier. Les jugements sont vierges.

Le fichier de contrôle des acheteurs du même relevé porte l’empreinte `67d4a8554adc88c7c6824d4cbb552b7f3943b2f8691933c9b10fc6e3705ea3`. La chaîne historique attend `3626f84ccf9a39ce6d8882f0d5f7463eb6bde860c90a26904a6992f5fed791e3`. Cette divergence interdit la substitution directe. Elle laisse ouverte la question des champs qui ont changé.

## Rejouer les huit traitements sur le relevé de décembre

La [collecte du 20 décembre 2026](https://github.com/fraware/frontiere-interet-public/actions/runs/50672343081) réunit les entrées et les résultats nécessaires au recalcul dans une archive. Les six [exécutions historiques](README.md#archives-et-reproduction) conservent leurs références d’origine. La collecte de décembre utilise le tirage de l’index 50650078631 et le code de la révision [4892321](https://github.com/fraware/frontiere-interet-public/tree/4892321c90de4c53802326482fa0ce3acf305e94). Les huit anciennes procédures dépendent toujours de fichiers expirés.

| Traitement | Contrôle du nouveau relevé |
| --- | --- |
| Vérification des identifiants | 16 identifiants distincts retrouvés dans les réponses administratives |
| Reconstitution des dossiers | 17 avis, avec les mêmes empreintes de réponse BOAMP que celles du registre publié |
| Correspondances sur l’acheteur | 2 avis avec un identifiant présent dans le corpus de référence formé des extraits AIFE et DGFiP |
| Suivi des avis cités | 3 avis retrouvés sur 3 |
| Inventaire des pièces | 20 avis examinés, 12 adresses distinctes, contenu des pièces hors périmètre |
| Lecture de trois fichiers mensuels | 85 184 notices de marchés |
| Seconde lecture hors connexion | 85 184 notices retrouvées |
| Extension à sept mois | 262 812 observations, 202 092 couples distincts formés du SIRET de l’acheteur et de la référence du marché |

Les deux extraits de référence et les sept fichiers mensuels couvrent des populations différentes. La recherche dans les fichiers mensuels exige à la fois la référence et l’acheteur. Elle retrouve une référence chez un autre acheteur. Aucun contrat commun n’est démontré. Les mois examinés sont août, octobre et décembre 2025, puis février, mars, avril et mai 2026.

### Contrôle hors connexion

Pendant la durée de conservation de 90 jours demandée à GitHub, récupérer l’archive avec un compte autorisé. Conserver une copie privée intégrale. Elle contient des réponses administratives et des éléments de l’échantillon à séparer des dossiers de lecture. L’empreinte SHA-256 du fichier ZIP original est `9c7778c5237c4c24876574513c30dafbad6d6f3aba4c48623af4adeea3664a53`.

```bash
dossier=$(mktemp -d)
gh run download 50672343081 --name reprise-acheteurs-50672343081 --dir "$dossier"
python -m scripts.relire_reprise_acheteurs "$dossier"
```

Pour une copie déjà extraite, passer le répertoire contenant `SHA256SUMS` à la seconde commande. Prévoir environ 600 Mio de disque pour les données décompressées. Le [programme de relecture](../scripts/relire_reprise_acheteurs.py) vérifie le manifeste et les 39 fichiers, relit les réponses enregistrées, reconstitue les dossiers et recalcule les résultats mensuels et le dédoublonnage. Seuls les horodatages de nouvelle exécution sont exclus des comparaisons de rapports.

### Nouvelle observation

Lancer la [procédure de reconstitution](../.github/workflows/reprise-acheteurs.yml) avec le dernier index disponible de la branche principale. En cas d’expiration de cet index, produire un [nouvel index](../.github/workflows/index-boamp-historique.yml). Le [contrôle préalable](../scripts/verifier_reprise_acheteurs.py) compare les 36 fiches recalculées et les 17 preuves de référence avant les requêtes administratives. Une divergence interrompt la reprise. Le catalogue des fichiers mensuels est relevé de nouveau puis confronté à une deuxième lecture du site officiel. L’inventaire des fichiers produits est conservé même en cas d’arrêt. Vérifier la réussite de l’exécution avant toute utilisation des résultats.

## Suivi du communiqué de sélection de l’ANR

Le [contrôle du 20 décembre 2026](https://github.com/fraware/frontiere-interet-public/actions/runs/50671862292) a retrouvé les six publications. Pour le communiqué de sélection, l’adresse initiale répondait par une erreur 404. La [page en français](https://anr.fr/fr/actus/details/news/science-avec-et-pour-la-societe-22-laureats-pour-co-construire-les-politiques-publiques-par-lexpe/) présente les quatre éléments attendus, à savoir le titre, la date, le programme et l’objet. Son empreinte éditoriale diffère de celle d’octobre. Le relevé conserve cette distinction et signale une modification à examiner. La liste officielle de sélection fait l’objet d’un contrôle séparé.
