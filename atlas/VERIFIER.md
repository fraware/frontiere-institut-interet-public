# Comment contester un résultat de Frontière ?

[Ouvrir les 45 fiches](https://frontiere-observatoire-public.onrender.com/atlas.html#vue=preuves) · [Chronologies](../docs/CHRONOLOGIES.md) · [Calculs et limites](../docs/DELAIS_ET_PREUVES.md)

Une ressource est annoncée, un expert est nommé, un rapport paraît. Quand le service a-t-il utilisé la contribution pour la première fois ? Commencez par identifier la tâche, le service et la trace qui permettrait de reconnaître cet usage. Une date exacte peut porter sur un tout autre événement.

## Trois vérifications à essayer

1. **Compter les témoignages.** Chez [France compétences](https://frontiere-observatoire-public.onrender.com/atlas.html#vue=preuves&ev=S001-E03), comparez l’audition et sa reprise. Une pièce datée de juillet décrivant la situation observée en juillet modifierait la conclusion. Une citation de l’audition d’avril ne prolonge pas l’observation.
2. **Changer la date retenue.** Pour les [PFAS](https://frontiere-observatoire-public.onrender.com/atlas.html#vue=preuves&ev=S027-E02), le rapport est remis le 15 avril 2026, la circulaire signée le 27 et le rapport publié le 28. La signature suit la remise de douze jours et précède la publication d’un jour. Pour attribuer une modification du texte à l’expertise, il faudrait examiner les versions de travail.
3. **Retirer une source.** Dans le [dossier DGA](https://frontiere-observatoire-public.onrender.com/atlas.html#vue=preuves&ev=S011-E03&filtre=retrait), quatre fiches dépendent de la même première adresse. Le filtre colore ces quatre fiches. Il ne supprime aucune pièce. Une référence complémentaire doit être examinée pour déterminer ce qu’elle établit à elle seule.

## Ce qui a été vérifié

La [lecture du 20 décembre](../donnees/lecture_chronologies_2026-12-20.json) reste la référence historique. Les 39 lectures sur passage, quatre sur extrait et deux mixtes décrivent le mode de consultation. Aucun de ces statuts ne certifie une relecture indépendante. Les deux rectifications antérieures figurent dans les fiches concernées.

Le [relevé du 22 décembre](acces_2026-12-22.json) porte sur les 35 adresses historiques distinctes, compléments compris. Le service de consultation a renvoyé un document pour 22 adresses. Une recherche a permis de retrouver cinq autres documents à la même adresse hors fragment de page. L’accès aux huit autres adresses reste non confirmé. Un extrait de moteur de recherche ne suffit pas pour compter une ouverture. Ce relevé décrit une consultation ponctuelle, susceptible d’utiliser une copie indexée. Il ne s’agit pas d’un contrôle permanent de disponibilité.

Sur sept fiches, aucune des adresses rattachées initialement à la fiche n’a permis d’ouvrir un document lors de ce contrôle. Six disposent désormais d’un accès complémentaire dans l’atlas. Pour les cinq premières fiches de Mayotte, le rapport lui-même était déjà cité sous une autre fiche. Pour Météo-France, le site institutionnel fournit un autre accès. La prise de fonctions à Mayotte demeure sur extrait.

Les [huit contrôles complémentaires](controles.json) précisent le point examiné. Trois concernent les fiches lues initialement sur extrait à l’IGN, chez Météo-France et à l’ASNR. Cinq concernent les dates du dossier de Mayotte. Ils ne valident pas chaque proposition des documents. Pour S018-E04, la présentation privilégie le fait directement localisé et signale la réserve sur l’attribution au Lab IA. Le texte initial reste consultable dans les chronologies.

## Décrire un désaccord

Sélectionnez une fiche et téléchargez **Préparer une objection**. Indiquez la proposition contestée, la pièce, sa page ou son paragraphe, la correction et sa conséquence. Si vous souhaitez la communiquer, utilisez les [modalités de contribution](../CONTRIBUTING.md) après avoir retiré toute donnée privée. Le site ne transmet aucun formulaire.

Cette lecture publique expose les conclusions existantes. Elle ne remplace pas le [protocole de relecture indépendante](../evaluation/PROTOCOLE_RELECTURE_SOURCES_HISTORIQUES_V1.md), qui prévoit des dossiers séparés pour les relecteurs.

## Reproduire les dénombrements

Depuis la racine du dépôt, exécuter les contrôles suivants.

~~~sh
python scripts/publier_chronologies.py --verifier
python scripts/mesurer_chronologies.py
python -m pytest tests/test_atlas.py
~~~

Le premier contrôle vérifie la concordance de la publication avec les registres. Le deuxième recompte les dates et calcule les écarts. Le troisième compare les fiches distribuées aux sources locales. Ces contrôles ne jugent ni la véracité des témoignages ni leur indépendance.
