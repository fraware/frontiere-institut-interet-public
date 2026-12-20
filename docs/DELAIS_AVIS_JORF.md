# Que mesure le délai qui sépare un avis d’un acte public ?

*Frontière · Institut pour l’intérêt public · 20 décembre 2026*

Le Journal officiel du 18 novembre 2026 publie un [arrêté du 3 novembre](https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000055098438). Le lendemain paraît un [arrêté du 21 octobre](https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000055102155). Les délais de publication sont respectivement de quinze et de vingt-neuf jours. Les deux actes citent un avis. Que nous apprend cette séquence sur le moment où une administration a fait usage d’une expertise ?

Sur quatre semaines de publication, **141 710 paires d’actes paraissent dans l’ordre inverse de leurs dates**. Pourtant, parmi les 64 couples acte-organisme entièrement datés, remplacer la date de l’acte par celle de sa publication conserve exactement les sept cas situés à trente jours ou moins du dernier avis. La chronologie et le classement à un seuil répondent à deux questions différentes. Une troisième, celle du premier usage, appelle une pièce supplémentaire.

[Plan publié avant les calculs](https://github.com/fraware/frontiere-institut-interet-public/blob/27d98716acbb4b1cbfa7634ce37cc62cdccb643f/donnees/jorf/PROTOCOLE.md) · [Données et reproduction](../donnees/jorf/README.md) · [Citations relevées](../donnees/jorf/citations.csv)

## Pourquoi partir des actes

Les travaux de [Carol Weiss](https://doi.org/10.2307/3109916) distinguent plusieurs usages de la recherche. Un résultat modifie parfois une option précise. Il arrive aussi que des années de travaux changent la manière de définir un problème. La seconde trajectoire se prête mal à la recherche d’un premier jour d’usage. Notre question concerne les contributions délimitées, rattachables à une tâche et à un destinataire.

Dans leur [revue systématique](https://doi.org/10.1186/1472-6963-14-2), Oliver et ses collègues relèvent parmi les obstacles fréquemment cités la difficulté d’accéder à des travaux pertinents au moment utile. Le cadre [SPIRIT](https://doi.org/10.1016/j.socscimed.2015.05.009) distingue les capacités d’un organisme, ses échanges avec la recherche et les usages qui en résultent. Pour mesurer ces derniers, [Makkar et ses collègues](https://doi.org/10.1093/reseval/rvv044) associent entretiens et analyse documentaire. Le jour où l’administration reçoit une réponse et celui où elle la mobilise constituent deux objets d’enquête.

Un autre calendrier est celui du public. Les [travaux de Haustein, Bowman et Costas](https://arxiv.org/abs/1505.00796) montrent combien le choix de la date influe sur la mesure de la diffusion des articles scientifiques. Notre [étude exploratoire de 17 avis de la Haute Autorité de santé](AVIS_ET_DECISIONS.md) a rencontré ce problème dans un arrêté qui citait déjà un avis encore absent, à cette date, du calendrier de mise en ligne de la HAS. Partir des avis trouvés sur un site sélectionne les documents que le site permet de découvrir.

Nous partons ici de l’autre extrémité de la relation, l’acte publié. Son préambule comporte des visas qui indiquent notamment des textes de référence et certaines consultations. Le [Guide de légistique, fiche 3.1.5](https://www.legifrance.gouv.fr/contenu/Media/files/autour-de-la-loi/guide-de-legistique/2024_12_05_fiche_3.1.5_visas_ordonnance_0.pdf) distingue la mention de l’avis et celle de la saisine. Cette distinction permet de retrouver des avis à partir de leur citation. Elle introduit aussi sa propre sélection. Les travaux qui aboutissent à un abandon de projet, les conseils informels et les contributions sans trace dans les visas peuvent échapper au recensement.

## Une population définie par la publication

Du 16 novembre au 13 décembre 2026 inclus, les 24 sommaires consécutifs du [fonds de la DILA](https://www.data.gouv.fr/datasets/jorf-les-donnees-de-l-edition-lois-et-decrets-du-journal-officiel), numéros 268 à 291, renvoient à 2 414 textes distincts. Chaque référence rejoint une version datée du jour du numéro. Les deux versions observées du sommaire du 10 décembre diffèrent de deux rapports. Le choix de la dernière conserve la même population de **1 220 arrêtés et 316 décrets**, actes individuels compris. Le champ de diffusion du fonds et sa classification délimitent cette exhaustivité.

Parmi ces 1 536 actes, 1 215 ont un champ de visas renseigné. La recherche des six organismes prévus y relève 123 clauses dans 91 actes. Le [décret du 11 décembre](https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000055241874) cite à la fois l’Arcep et le Conseil national d’évaluation des normes (CNEN). Il apporte deux observations pour les avis et une seule pour la chronologie des actes. Une clause peut renvoyer à plusieurs avis et un acte à plusieurs clauses concernant le même organisme.

Pour chaque couple, nous retenons la date la plus récente citée dans ces clauses. Dix couples entièrement datés présentent plusieurs dates distinctes. Huit autres ont une date connue et au moins une clause non datée. Vingt sont entièrement dépourvus de date d’avis. Les deux derniers groupes entrent dans le calcul des bornes. La détection repose sur le libellé des visas. Une relecture humaine indépendante des inclusions, des exclusions et des associations de dates reste à conduire.

## Ce que les dates permettent d’identifier

Soient $B$ le jour où un service formule un besoin, $S$ celui de la saisine, $A$ celui de l’avis, $D$ la date de l’acte, $P$ celle de son numéro au Journal officiel et $U$ le premier usage de la contribution par le service. Les lettres désignent des jours calendaires. On compte zéro pour deux événements du même jour.

La quantité recherchée par Frontière est $T=U-B$. Elle suppose qu’un usage ait effectivement eu lieu. Pour le mesurer, on pourrait par exemple rechercher la première version d’une note de décision qui applique une recommandation à une option précise. Un visa indique qu’un avis figure parmi les références de l’acte. Il laisse ouverte la manière dont le service s’en est servi.

### Deux substitutions de date

En présence d’un avis daté, on observe $L=D-A$. Si l’on retient la publication comme terme final, on obtient $L'=P-A$. La décomposition

$$
L'=L+(P-D)
$$

isole exactement la part du délai imputable au choix de la date finale. Pour un seuil $h$ et $P\geq D$, la différence des nombres de cas classés dans le délai est le nombre de couples tels que $D-A\leq h<P-A$. Un cas qui franchit le seuil change de catégorie même si la médiane de la série bouge peu.

Pour deux actes $i$ et $j$ avec $D_i<D_j$, posons $g_k=P_k-D_k$. Leur ordre est inversé à la publication si et seulement si $g_i-g_j>D_j-D_i$. L’égalité produit une publication le même jour. Les délais de publication sont donc à comparer à la distance entre les actes.

### De l’avis à l’usage

Quelles hypothèses rendraient $T$ calculable ? Supposons que la saisine soit connue et que le service ait utilisé la version finale de l’avis au plus tard à la date de l’acte. Supposons aussi $B\leq S\leq A\leq U\leq D$. Alors

$$
T=(S-B)+(A-S)+(U-A).
$$

Si la formulation du besoin précède la saisine de zéro à $b$ jours, on obtient

$$
A-S\leq T\leq D-S+b.
$$

Les deux bornes sont atteignables. Prendre $B=S$ et $U=A$ réalise la première. Prendre $B=S-b$ et $U=D$ réalise la seconde. Chaque durée entière intermédiaire s’obtient en répartissant les jours supplémentaires sur les deux intervalles libres. La largeur de la plage vaut $D-A+b$. Ainsi, même si le besoin naît le jour de la saisine, l’écart mesuré dans l’étude représente la largeur de l’incertitude sur la durée recherchée.

Lorsque la saisine manque aussi, les seules dates $A,D,P$ sont compatibles avec toute durée entière positive ou nulle sous ces hypothèses d’ordre, en l’absence de contrainte sur l’ancienneté du besoin. Pour une durée $t$, prendre $U=A$ et $B=S=A-t$. Enfin, si la contribution a été préparée oralement avant l’avis, ou si le visa est purement formel, il faut réexaminer l’ordre supposé ou l’existence même de $U$.

### Dates inconnues et absence d’avis

Dans un ensemble de $N>0$ couples retenus, supposons que $k$ satisfassent au seuil et que $m$ soient indéterminés. La proportion est comprise entre $k/N$ et $(k+m)/N$. Ces bornes résultent des deux affectations extrêmes des observations inconnues. Elles suivent la démarche d’[identification partielle de Manski](https://doi.org/10.1016/j.ijar.2004.10.006). Elles portent sur les couples recensés. Les avis absents des visas, les consultations informelles et les besoins abandonnés échappent à ce dénominateur.

## Comparer les organismes quand les dates manquent

Les médianes des trois premières colonnes de délais se rapportent aux seuls couples entièrement datés. Toutes les durées sont en jours. La dernière colonne porte sur tous les couples du groupe.

| Organisme | Couples datés / recensés | Avis à acte | Avis à publication | Acte à publication | Acte à 30 jours ou moins parmi les datés | Bornes de la médiane avis à acte |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Haute Autorité de santé (HAS) | 41/69 | 213 | 217 | 3 | 0/41 | 79 à 679 |
| CNEN | 16/16 | 51,5 | 62 | 2 | 6/16 | 51,5 |
| CNIL | 5/5 | 85 | 87 | 2 | 1/5 | 85 |
| Arcep | 1/1 | 275 | 277 | 2 | 0/1 | 275 |
| Anses | 1/1 | 1 453 | 1 459 | 6 | 0/1 | 1 453 |
| Commission de régulation de l’énergie | 0/0 | — | — | — | — | — |
| Ensemble | 64/92 | 178,5 | 183,5 | 2 | 7/64 | 79 à 210 |

Pour retrouver les bornes, attribuer à chaque durée incomplète son minimum, zéro jour, puis son maximum, l’ancienneté du dernier avis connu lorsqu’il en existe un. Sinon, laisser la durée libre vers le haut. La médiane croît au sens large avec chaque valeur. Les deux médianes extrêmes sont donc réalisables dans un modèle où chaque date manquante varie librement sous la seule contrainte d’antériorité. Des avis communs identifiés ou des dates de saisine rapprochées resserreraient ces bornes. Il s’agit d’une analyse complémentaire au plan initial.

**La HAS et le CNEN illustrent la différence entre incertitude sur les dates et sensibilité à la composition du corpus.** La médiane des 69 couples HAS occupe le 35ᵉ rang. Même en plaçant les 28 durées inconnues en tête, elle atteint la septième durée connue, 79 jours. Sur les quatre semaines, elle dépasse donc les 51,5 jours du CNEN pour toute attribution admissible des dates manquantes. La comparaison avec les 85 jours de la CNIL est indéterminée.

Cinq des six durées courtes du CNEN se rapportent au 5 novembre 2026. Retirer ces cinq observations porte sa médiane à 90 jours. Huit durées HAS connues sont strictement inférieures à 90 jours et une vaut 90. Pour que la médiane HAS tombe strictement sous 90 jours, il faudrait donc qu’au moins 27 des 28 durées inconnues soient inférieures à 90 jours. **Deux durées manquantes établies à 90 jours ou davantage suffiraient à exclure cette inversion.** Cette propriété désigne des pièces à rechercher en priorité. Une date commune signale un regroupement possible, elle laisse ouverte l’identité des avis.

Les 28 lacunes concernent toutes la commission de la transparence. Parmi ses 54 couples, 26 sont datés, avec une médiane de 196,5 jours. Les douze couples de la commission des dispositifs médicaux sont datés (243 jours), comme les trois mentions directes de la HAS (207 jours). Restreindre la comparaison aux seules mentions directes change donc radicalement les effectifs. Les différences de procédure, l’ancienneté des avis repris et le choix des dossiers publiés interdisent d’attribuer les écarts à la rapidité des organismes.

## Deux conséquences du choix de la date finale

### Compter les franchissements

À trente jours, le résultat sur les cas complets est de 7/64 (10,9 %) pour les deux dates finales. Sur les 92 couples, la proportion compatible avec les lacunes va de 7/92 à 35/92 (7,6 % à 38,0 %). La stabilité constatée sur les cas complets laisse possibles jusqu’à 28 changements de catégorie. Pour chaque durée inconnue, on vérifie si sa plage de valeurs rencontre les jours strictement supérieurs à $h-g$ et inférieurs ou égaux à $h$, avec $g=P-D$.

| Seuil en jours | Acte dans le délai sur 64 | Publication dans le délai sur 64 | Franchissements sur 64 | Franchissements possibles sur 92 |
| ---: | ---: | ---: | ---: | ---: |
| 7 | 0 | 0 | 0 | 0 à 28 |
| 14 | 2 | 0 | 2 | 2 à 30 |
| **30** | **7** | **7** | **0** | **0 à 28** |
| 60 | 12 | 11 | 1 | 1 à 29 |
| 90 | 23 | 21 | 2 | 2 à 26 |
| 180 | 36 | 30 | 6 | 6 à 28 |

Seul le seuil de trente jours était prévu. À 180 jours, six couples changent de catégorie. Ces seuils complémentaires décrivent la distribution des cas proches des limites. En prenant le premier avis cité, la médiane passe de 178,5 à 180 jours pour l’acte et de 183,5 à 193,5 pour la publication. Le résultat à trente jours demeure inchangé.

En retirant successivement chacune des quatre semaines de publication, la médiane des durées complètes jusqu’à l’acte varie de 145,5 à 180 jours. Les fractions à trente jours sont, dans l’ordre des semaines retirées, 5/42, 5/49, 6/50 et 5/51. Retirer successivement chaque groupe de plusieurs actes ayant le même organisme et la même dernière date d’avis conduit à des fractions allant de 2/59 à 7/58. Les semaines et les groupes se recouvrent.

### Reconstituer l’ordre des actes

| Comparaison de deux actes distincts | Tous les actes | Actes avec citation retenue |
| --- | ---: | ---: |
| Même date d’acte, toutes publications confondues | 46 170 | 332 |
| Dates d’acte distinctes, même publication | 44 762 | 201 |
| Ordre strict conservé | 946 238 | 3 165 |
| Ordre strict inversé | 141 710 | 397 |
| Total | 1 178 880 | 4 095 |

Parmi les paires strictement ordonnées aux deux étapes, 141 710 sur 1 087 948 (13,0 %) changent d’ordre. La proportion est de 397 sur 3 562 (11,1 %) pour les actes avec citation retenue. Chaque acte intervient dans de nombreuses paires. Ces nombres décrivent le corpus et les paires partagent des observations. Une inférence binomiale fondée sur autant de tirages indépendants serait injustifiée.

## Un dossier où la demande est datée

Le [préambule de l’avis 2026.0028/AC/SBP](https://www.has-sante.fr/upload/docs/application/pdf/2026-05/dir1/ac_2026_0028_sbp_app_543_avis_pcn_11_dlr_chronique_scd_ide_cd_20260507_vd.pdf) sur un protocole de coopération en matière de douleur chronique situe la transmission de la demande au 12 mars 2024. Le collège de la HAS délibère le 7 mai 2026. La [notice publique](https://www.has-sante.fr/jcms/p_3995993/fr/avis-n2026-0028/ac/sbp-du-7-mai-2026-du-college-de-la-haute-autorite-de-sante-relatif-au-protocole-de-cooperation-national-prise-en-charge-des-patients-presentant-une-douleur-chronique-par-des-infirmiers-experts-douleur-en-cooperation-avec-le-medecin-dans-les-structures-douleurs-chroniques-labellisees-sdc) date la mise en ligne du 12 mai. L’[arrêté du 30 novembre 2026](https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000055222835) cite le numéro et la date de l’avis.

| Étape | Date | Jours depuis la transmission de la demande |
| --- | --- | ---: |
| Transmission documentée | 12 mars 2024 | 0 |
| Délibération | 7 mai 2026 | 786 |
| Mise en ligne de l’avis | 12 mai 2026 | 791 |
| Date de l’arrêté | 30 novembre 2026 | 993 |

Le seul arrêté permet de mesurer 207 jours de l’avis à l’acte. Le texte de l’avis ajoute 786 jours en amont et mentionne plusieurs autres consultations au printemps 2024. Attribuer ces 786 jours au travail continu de la HAS supposerait de connaître les reprises du dossier, les périodes d’attente et les contributions successives.

Pour une question limitée au premier usage de l’avis final après transmission de la demande, sous l’hypothèse d’un usage au plus tard le jour de l’arrêté, l’intervalle est de 786 à 993 jours. La mise en ligne cinq jours après la délibération indique quand la notice est devenue publique selon la HAS. Elle laisse ouvertes la date de réception par le service et celle de sa première utilisation. Pour resserrer cette plage, il faudrait par exemple une version datée du projet d’arrêté reprenant une modification caractéristique de l’avis et la trace de sa discussion.

## Ce que l’on apprendrait en retrouvant les pièces de travail

Dans sept actes, les ministres indiquent avoir décidé de suivre un avis de la commission de la transparence, comme pour [BREYANZI](https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000055150620). Trois de ces sept couples ont une date d’avis inconnue. Ce repérage exploratoire montre qu’une indication explicite sur le rôle de l’avis coexiste parfois avec une chronologie lacunaire. Même lorsque la date figure dans le visa, la première discussion du contenu au sein du service demande une autre source.

Le point de départ de l’étude impose sa limite principale. Un acte publié pendant ces quatre semaines a déjà franchi l’étape de la décision. Les avis encore en attente, les projets abandonnés et les actes publiés hors période échappent à cette sélection. En outre, les six organismes partagent le même canal de publication. Les observations apportent une comparaison de procédures et de pratiques documentaires. Leur indépendance statistique et leur représentativité annuelle restent à établir.

Deux enquêtes permettraient de progresser. La première partirait des saisines consécutives dans plusieurs services et suivrait aussi les abandons et les dossiers ouverts à la clôture. La seconde comparerait, pour chaque dossier, la transmission de l’avis, les versions datées du projet et le motif consigné de la modification. Deux lecteurs travaillant séparément identifieraient la première trace d’usage, en distinguant recommandation appliquée, recommandation écartée après examen et simple référence. Une première trace tardive borne l’usage par le haut. Pour le situer plus précisément, il faudrait également documenter la dernière étape où le service ignorait encore le contenu.

Le délai de l’avis à l’acte a ainsi une interprétation utile pour l’enquête. Sous les hypothèses explicitées plus haut, il mesure la marge d’incertitude que les pièces de travail permettraient de réduire. La publication renseigne, elle, sur la chronologie accessible au public. Le choix de la pièce à rechercher dépend de celle de ces deux chronologies que l’on cherche à établir.
