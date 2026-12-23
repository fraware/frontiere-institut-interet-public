# Atlas de l’action publique

[Édition du 23 décembre 2026](https://github.com/fraware/frontiere-interet-public/releases/tag/atlas-2026-12-23) · [Retour au projet](../README.md)

| Explorer en ligne | Version hors ligne | Vérifier |
| --- | --- | --- |
| [Qui sait encore faire ?](https://frontiere-observatoire-public.onrender.com/releve.html) | [Télécharger le fichier HTML](https://github.com/fraware/frontiere-interet-public/releases/download/atlas-2026-12-23/Frontiere_Releve.html) | [Méthode](../capacites/releve/README.md) |
| [Après la rupture · Comparaisons et échéances](https://frontiere-observatoire-public.onrender.com/suivi.html) | [Télécharger le fichier HTML](https://github.com/fraware/frontiere-interet-public/releases/download/atlas-2026-12-23/Frontiere_Suivi.html) | [Méthode](../capacites/suivi/README.md) |
| [Cinquante trajectoires de capacités publiques](https://frontiere-observatoire-public.onrender.com/trajectoires.html) | [Télécharger le fichier HTML](https://github.com/fraware/frontiere-interet-public/releases/download/atlas-2026-12-23/Frontiere_Trajectoires.html) | [Méthode](../capacites/panel/README.md) |
| [Atlas · Carte, relations, délais, preuves et capacités](https://frontiere-observatoire-public.onrender.com/atlas.html) | [Télécharger le fichier HTML](https://github.com/fraware/frontiere-interet-public/releases/download/atlas-2026-12-23/Frontiere_Atlas_interactif.html) | [Code de calcul](../scripts/atlas.py) |

Le simulateur utilise des situations fictives. Pour retrouver les faits documentés, ouvrez les trajectoires, puis le suivi. L’atlas conserve les neuf tâches initiales pour permettre la comparaison avec la série élargie.

Ouvrez le fichier HTML dans un navigateur récent compatible avec la décompression gzip intégrée. Les calculs se font sur votre appareil. Seule la consultation des pièces originales exige une connexion. Dans l’atlas général, **Image** produit un PNG. **Partager** copie un lien sur le site ou un code dans le fichier autonome. Dans ce dernier cas, transmettez le fichier et le code à coller dans **Ouvrir une sélection**.

[Reproduire les quatre explorations](../docs/REPRODUCTIBILITE.md#capacités-publiques) · [Vérifier la figure de couverture](../scripts/figure_couverture.py)

## 01 · Combien de structures la carte laisse-t-elle de côté ?

Choisissez **Mathématiques et leurs interactions**, examinez Paris puis ouvrez les fiches non localisées. Changez de discipline. Le nombre de fiches absentes de la carte varie lui aussi. Pour comparer deux communes, vérifiez les adresses manquantes et les rattachements à une adresse centrale.

- Les [4 767 fiches du RNSR](../institutionnel/entites/rnsr) du 8 octobre 2026 comptent chacune une fois dans une sélection. Plusieurs domaines scientifiques peuvent figurer sur une même fiche. Additionner les disciplines introduirait des doubles comptes.
- Le nom communal normalisé et le préfixe postal doivent désigner une seule commune parmi les mairies géolocalisées. Le traitement retire les accents, la ponctuation et la mention Cedex, développe St et Ste en début de nom et exige cinq chiffres. Le rapprochement utilise deux chiffres en métropole, 20 en Corse et trois dans les départements ultramarins.
- Le point représente la première adresse de mairie exploitable dans les fichiers ordonnés de [l’Annuaire](../institutionnel/entites/locales), pour une [commune du Code officiel géographique](../institutionnel/territoires/cog). Les coordonnées sont arrondies au millième de degré. Le rapprochement peut échouer ou être erroné, en particulier aux frontières postales.
- **4 047 fiches** sont situées dans **266 communes** et **720** restent accessibles sans point. Le cadrage francilien est rectangulaire. Les encarts ultramarins changent d’échelle géographique. Les disques peuvent se recouvrir, la liste donne les effectifs exacts. L’adresse déclarée ne renseigne ni sur les effectifs de chercheurs ni sur la disponibilité d’une expertise.

## 02 · Qui retrouve-t-on de l’autre côté d’un marché ?

Partez de l’université de Bordeaux. Parmi ses 27 fournisseurs repérés, choisissez-en un puis suivez les autres acheteurs qui le citent. Inversez le parcours. Le nombre de voisins dépend des identifiants disponibles et du périmètre des avis.

**Avis d’attribution.** Dans les [fichiers quotidiens](../institutionnel/marches_attribues/quotidiens) du 1ᵉʳ septembre au 19 décembre 2026, 17 331 des 19 359 lignes indiquent une attribution. Chacune des deux parties doit avoir un SIREN unique à neuf chiffres marqué connu, un nom renseigné et une catégorie juridique de 3000 à 9999. On exige des SIREN distincts et une référence d’avis au format attendu. Cette sélection écarte notamment les cellules à plusieurs identifiants. Le dernier nom admissible rencontré dans les fichiers triés sert de libellé.

Les **8 582 lignes** retenues forment **5 332 paires**. Plusieurs lots ou versions peuvent citer une paire dans le même avis. L’interface sépare pièces et avis distincts. Un lien documente une attribution déclarée. Pour évaluer une dépendance économique, il faudrait aussi connaître les dépenses exécutées, les solutions de remplacement et la couverture des achats.

**Hiérarchie administrative.** Changez de registre pour examiner les huit centres rattachés à Inria dans les [annuaires de la DILA](../institutionnel/relations). Les 12 225 mentions de rattachement direct donnent 12 224 paires orientées. Une tutelle ne prouve ni financement ni collaboration scientifique. Aucun rapprochement entre registres ne repose sur la ressemblance des noms.

Les voisins sont classés par nombre décroissant de liens dans le sens inverse, puis par nom. Le dessin montre neuf voisins par page et jusqu’à neuf autres entités liées au voisin sélectionné. Les listes permettent de poursuivre le parcours. Les résultats de recherche portent sur le rôle choisi.

## 03 · Quel seuil rend la date de publication décisive ?

Dans **Délais**, passez de **30 j** à **180 j**. Les six carrés de la catégorie « Publication seule au-delà du seuil » au second seuil représentent des actes pris dans le délai mais publiés après son expiration. Ouvrez-les, puis changez d’avis de référence ou de semaine. La courbe recalcule les 366 seuils entiers de 0 à 365 jours, à population fixée.

Sur 1 536 décrets et arrêtés parus du 16 novembre au 13 décembre 2026, 91 actes donnent 92 couples acte-organisme. Chaque couple entièrement daté contribue une fois. Le cas change de catégorie si le délai jusqu’à l’acte est inférieur ou égal au seuil et le délai jusqu’à la publication strictement supérieur. Les deux délais partent du même avis. Une citation ne date pas le premier usage de l’expertise.

Le [protocole](../donnees/jorf/PROTOCOLE.md) retient 30 jours. Sur les **64 couples entièrement datés**, les deux calculs donnent 7 à ce seuil. À 180 jours, 36 contre 30 constitue une comparaison exploratoire. Les seuils voisins sont liés. Le maximum observé après balayage ne vaut pas confirmation indépendante.

Pour les 28 couples incomplets, une date inconnue peut remonter arbitrairement loin et ne peut dépasser l’acte. Le dernier avis ne peut précéder la dernière date connue, le premier ne peut suivre la première. On ajoute le décalage de publication observé. Les bornes comptent les cas nécessairement puis possiblement dans le délai, sur tous les couples sélectionnés. Les [visas extraits](../donnees/jorf/citations.csv) restent à relire indépendamment. [Lire l’étude et ses limites](../docs/DELAIS_AVIS_JORF.md).

## 04 · Les mêmes paires peuvent-elles donner deux réponses opposées ?

[Comparer les semaines](https://frontiere-observatoire-public.onrender.com/atlas.html#vue=temps) puis [changer les poids](https://frontiere-observatoire-public.onrender.com/atlas.html#vue=temps&mode=poids). L’exploration porte sur les 1 536 actes, avec ou sans avis. [Analyse, critères de réfutation et réplication](TEMPS.md) · [294 lignes de résultats](ordres.csv) · [Première édition](https://github.com/fraware/frontiere-interet-public/releases/tag/atlas-2026-12-22)

## 05 · Que prouve chaque document ?

[Examiner les dossiers](https://frontiere-observatoire-public.onrender.com/atlas.html#vue=preuves) · [Simuler le retrait du rapport sur la DGA](https://frontiere-observatoire-public.onrender.com/atlas.html#vue=preuves&ev=S011-E03&filtre=retrait) · [Guide de vérification](VERIFIER.md) · [Deuxième édition](https://github.com/fraware/frontiere-interet-public/releases/tag/atlas-2026-12-22-2)

## 06 · Qui peut reprendre la tâche ?

[Comparer les tâches](https://frontiere-observatoire-public.onrender.com/atlas.html#vue=capacites&obs=TEL01) · [Retirer une source commune](https://frontiere-observatoire-public.onrender.com/atlas.html#vue=capacites&obs=TEL01&niveau=1&sans=P01) · [Étude et réplication](../capacites/README.md) · [Troisième édition](https://github.com/fraware/frontiere-interet-public/releases/tag/atlas-2026-12-22-3)

Choisissez les exécutions datées et comparez les traces de paiement aux épisodes météorologiques. Les points indiquent l’ordre des fiches, sans échelle de durée. Chaque point donne accès au passage à retrouver, à la limite du constat et à une épreuve proposée.

## Reproduire et contrôler

Depuis la racine du dépôt, avec Python 3.11 ou 3.12, la première commande reconstruit les six jeux de données dans un dossier séparé. Le test compare les données distribuées après décompression aux calculs sur les registres. La dernière commande assemble la version distribuée.

```sh
python -m scripts.atlas --sortie /tmp/frontiere-atlas
python -m pytest tests/test_atlas.py
python -m scripts.atlas --autonome Frontiere_Atlas_interactif.html
```

Sans option, le générateur actualise les données de la page dans le dépôt. Le navigateur lit du JSON comprimé en gzip et encodé en base64. Les octets de compression peuvent varier selon la bibliothèque du système. Les essais de navigation utilisent Node 22, Playwright 1.57.0 et Chromium avec `node --test tests/test_atlas.mjs`.

[Calculs](../scripts/atlas.py) · [Interface](../site_frontiere/atlas.js) · [Réutilisation du code, des textes et des sources tierces](../REUTILISATION.md)
