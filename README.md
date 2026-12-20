# Frontière

Institut pour l’intérêt public

**Combien de temps faut-il à une administration pour retrouver une compétence dont elle a besoin ?**

En avril 2025, le directeur général de France compétences explique au Sénat que son équipe a perdu la maîtrise du langage R pour analyser les comptes des opérateurs de compétences. La difficulté remonte à octobre 2024. Le [rapport parlementaire de juillet](https://www.senat.fr/rap/r24-807-1/r24-807-121.html) reprend son témoignage. Jusqu’à quelle date sait-on que la difficulté persiste ? Avril, date de l’audition. La date de rétablissement de cette compétence en interne reste inconnue.

Frontière étudie le parcours d’un besoin public, de son expression à la première contribution utile. Les [dix chronologies commentées](docs/CHRONOLOGIES.md) permettent d’examiner chaque événement, de retrouver sa source et de discuter ce qu’elle établit.

[Lire l’étude sur les délais](docs/DELAIS_ET_PREUVES.md) · [Comparer les voies de mobilisation](docs/COMPARER_LES_VOIES.md)

[Que mesure le délai qui sépare un avis d’un acte public ?](docs/DELAIS_AVIS_JORF.md) · 1 536 actes, six organismes recherchés et les limites de la comparaison.

[Quand la publication inverse l’ordre d’un avis et d’une décision](docs/AVIS_ET_DECISIONS.md) · 17 avis de la Haute Autorité de santé et quatre arrêtés rapprochés.

## Explorer les travaux

[Recherche](docs/INDEX.md#recherche) · [Méthodes](docs/INDEX.md#méthodes) · [Résultats](docs/INDEX.md#résultats) · [Données](docs/INDEX.md#données) · [Logiciel](docs/INDEX.md#logiciel) · [Reproduction](docs/INDEX.md#reproduction)

| Question | Point de départ |
| --- | --- |
| Que révèle une délibération sur l’usage d’un outil ? | [Onze délibérations locales](docs/DELIBERATIONS_LOCALES.md) |
| Quel délai mesurer pour un recrutement ou un avis scientifique ? | [Quatre cas et règles de calcul](docs/EXECUTION_TERRAIN_V1.md) |
| Comment distinguer une intention d’une action réalisée ? | [Rectification sur la sûreté nucléaire](donnees/NOTE_RECTIFICATION_ASNR_2026-10-08.md) |
| Comment repérer un besoin dans les marchés publics ? | [Six études de cas](docs/SIX_CAS_PILOTES_BOAMP_2026-10.md) |
| Quelle source consulter pour cette enquête ? | [Répertoire thématique des sources publiques](docs/SOURCES.md) |
| Où chercher une compétence publique ? | [Référentiel institutionnel](institutionnel/README.md) et [méthode de recherche](docs/RECHERCHE_CAPACITES_INSTITUTIONNELLES_V1.md) |
| Comment évaluer la méthode ? | [Protocole de comparaison](docs/EVALUATION_TECHNIQUE_V0.5.md) et [jeu réservé](evaluation/README.md) |

## Portée des observations

Le [corpus du 8 octobre 2026](donnees/README.md) rassemble 50 signaux sélectionnés pour l’étude. Les 10 chronologies regroupent 45 événements. Les dates ont une précision variable, du jour à l’intervalle de plusieurs années. Chaque événement dispose d’une première lecture documentaire. La [relecture indépendante](evaluation/PROTOCOLE_RELECTURE_SOURCES_HISTORIQUES_V1.md) constitue une étape distincte.

Ces cas éclairent des situations particulières. Leur sélection exclut une estimation de la fréquence des difficultés dans l’administration française. La supériorité de Frontière sur les pratiques habituelles reste à établir.

<details>
<summary>Couverture de l’annuaire administratif et du référentiel géographique</summary>

Ces chiffres décrivent les fichiers intégrés. Ils renseignent sur la couverture des sources. La disponibilité effective des équipes se vérifie auprès de chaque organisme.

<!-- FRONTIERE:ETAT_REFERENTIEL:DEBUT -->
| Couverture institutionnelle | État |
| --- | ---: |
| Enregistrements de l’Annuaire de l’administration couverts | 93 742 / 93 742 |
| Services issus du Référentiel de l’organisation administrative de l’État | 7 908 |
| Services et guichets locaux issus de l’Annuaire | 85 834 |
| Relations hiérarchiques résolues dans l’organisation de l’État | 8 076 |
| Relations hiérarchiques résolues parmi les services locaux | 4 158 |
| Unités territoriales issues du Code officiel géographique 2026 | 40 345 |
| Relations entre unités territoriales | 150 421 |
| Références de l’Annuaire reliées à une unité territoriale actuelle | 305 508 / 305 515 |
| Références territoriales anciennes expliquées par l’historique officiel | 7 / 7 |
<!-- FRONTIERE:ETAT_REFERENTIEL:FIN -->

</details>

## Reproduire les contrôles

Depuis la racine du dépôt, avec Python 3.11 ou 3.12 et sa bibliothèque standard.

```bash
python scripts/verifier_corpus_public.py
python scripts/verifier_passages_sources.py
python scripts/auditer_filiation_chronologies.py
python scripts/publier_chronologies.py --verifier
```

Le premier contrôle examine les sources inscrites directement dans les chronologies. Le deuxième consulte les fiches séparées qui localisent les passages. Les deux derniers vérifient les changements de version et la concordance du document publié avec les données. La lecture des pièces originales relève de l’examen documentaire.

## Essayer l’application en local

Le prototype traite des données de démonstration. En l’absence d’authentification, réserver son usage à la machine locale et aux données publiques ou fictives. Consulter les [précautions de sécurité](SECURITE.md).

```bash
git clone https://github.com/fraware/frontiere-institut-interet-public.git
cd frontiere-institut-interet-public
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m pytest
python scripts/initialiser_demonstration.py
python -m uvicorn app.main:app --host 127.0.0.1
```

Sous PowerShell, remplacer la commande d’activation par `.\.venv\Scripts\Activate.ps1`. Ouvrir [l’application locale](http://127.0.0.1:8000).

## Documentation et citation

Consulter le [guide de lecture](docs/README.md), les [instructions de reproduction](docs/REPRODUCTIBILITE.md) et les [règles de contribution](CONTRIBUTING.md). Pour signaler une erreur, indiquer l’événement concerné, la pièce et le passage qui motive la correction.

Pour citer le logiciel, utiliser les [métadonnées de citation](CITATION.cff). Pour citer un résultat, préciser également la révision Git, le fichier et l’identifiant de l’événement. Le dépôt ne déclare aucune licence ouverte.
