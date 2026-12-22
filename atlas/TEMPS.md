# Une hausse qui devient une baisse

[Changer les poids](https://frontiere-observatoire-public.onrender.com/atlas.html#vue=temps&mode=poids) · [Comparer les semaines](https://frontiere-observatoire-public.onrender.com/atlas.html#vue=temps) · [Effectifs complets](ordres.csv)

Deux actes sont datés du mardi et du jeudi. Si celui du jeudi paraît le premier, leur ordre est inversé. En décalant la seconde date au vendredi, on pourrait s’attendre à ce qu’une inversion devienne plus rare. Dans les 24 numéros du Journal officiel étudiés, la réponse dépend de la manière de choisir le premier acte.

![Inversions à deux et trois jours et variation après retrait de chaque date de parution](poids.png)

## Ce que l’on choisit au hasard

L’analyse porte sur les 1 536 décrets et arrêtés parus du 16 novembre au 13 décembre 2026, y compris les actes sans avis cité. Chaque paire a un acte initial, celui dont la date est la plus ancienne. On écarte ici les parutions simultanées. Les calculs utilisent des jours calendaires et les dates figurant dans les [textes](../donnees/jorf/textes.csv) et [sommaires](../donnees/jorf/sommaires.csv).

| Mode de tirage | Deux jours | Trois jours | Écart en points |
|---|---:|---:|---:|
| Une paire parmi toutes les paires | 9 963 / 46 238 | 14 952 / 52 520 | +6,92 |
| Une paire parmi celles dont l’acte initial est comparable aux deux écarts | 9 311 / 41 939 | 12 216 / 44 202 | +5,44 |
| Un acte initial parmi les 1 004 communs, puis l’un de ses partenaires | 24,93 % | 21,57 % | −3,37 |

Le passage de la première à la deuxième ligne élimine les actes initiaux qui manquent de partenaires à l’un des écarts. Le passage à la troisième conserve exactement les paires de la deuxième. Il suffit de changer leur poids pour inverser le signe de la variation. Un acte initial qui admet cinquante partenaires pèse cinquante fois plus qu’un acte qui en admet un seul dans la deuxième ligne. Les deux actes pèsent autant dans la troisième.

### D’où viennent les 8,80 points de différence ?

Sur les actes initiaux communs, soit $n_i(d)$ le nombre de partenaires admissibles de l’acte $i$ à distance $d$ et $r_i(d)$ la fraction de ces partenaires publiés avant lui. Avec une moyenne et une covariance de population sur les mêmes actes initiaux, la définition de la covariance donne

$$
R_{\mathrm{paire}}(d)-R_{\mathrm{acte}}(d)
=\frac{\sum_i n_i(d)r_i(d)}{\sum_i n_i(d)}-\overline{r(d)}
=\frac{\operatorname{Cov}(n(d),r(d))}{\overline{n(d)}}.
$$

À deux jours, les actes ayant beaucoup de partenaires tendent à présenter moins d’inversions. Leur poids abaisse la moyenne de 2,73 points. À trois jours, il la relève de 6,07 points. Cette composante change donc de 8,80 points. Les écarts sont calculés avant arrondi.

La comparaison conserve les actes initiaux. Leurs partenaires, les jours de la semaine et la composition des numéros peuvent changer. On ne peut en déduire ce qui se passerait si une administration reportait un acte d’une journée.

En retirant successivement chaque date de publication et en reconstruisant les groupes, la variation à poids égal par acte reste négative dans les 24 cas, de −4,96 à −1,49 point. Les retraits se recouvrent. Ils ne constituent pas 24 réplications.

## Pourquoi quatre semaines dépassent-elles chacune des quatre ?

Pour les actes pris à un jour d’intervalle, les taux hebdomadaires sont 26,6 %, 31,8 %, 31,0 % et 23,9 %. Le taux global atteint 32,3 %. Les paires admissibles changent quand la fenêtre s’élargit.

| Parution des deux actes | Inversions | Paires hors égalités | Taux |
|---|---:|---:|---:|
| Même semaine | 8 687 | 30 684 | 28,3 % |
| Semaines différentes | 9 647 | 26 116 | 36,9 % |
| Ensemble | 18 334 | 56 800 | 32,3 % |

Les paires entre semaines apportent plus de la moitié des inversions. Une moyenne des quatre taux hebdomadaires omettrait ces 26 116 paires. Les 9 149 parutions simultanées appartiennent toutes au premier groupe. Le lecteur peut les réintégrer dans les dénominateurs. L’atlas sépare aussi arrêtés et décrets. Le total inclut les paires mixtes.

## Hypothèses et réplication prospective

Les comparaisons ci-dessus sont exploratoires. Le choix de deux et trois jours suit l’examen des quatorze écarts. Les critères ci-dessous sont fixés pour une nouvelle fenêtre, du **4 au 31 janvier 2027 inclus**, en quatre semaines du lundi au dimanche. Les résultats restent inconnus. La version Git de ce texte fixe le plan avant la fenêtre, sans enregistrement externe.

1. **Hypothèse principale.** Sur les actes initiaux communs, le taux par paire augmente strictement entre deux et trois jours et le taux à poids égal par acte baisse strictement. Si l’une des deux conditions échoue, y compris par égalité, la prédiction est réfutée pour cette fenêtre.
2. **Hypothèse secondaire.** À un jour d’écart, le taux des paires publiées sur deux semaines distinctes dépasse strictement celui des paires publiées la même semaine. Un écart nul ou négatif réfute cette prédiction.
3. **Contrôle de sensibilité.** Refaire la comparaison principale en retirant chaque date de publication séparément. Signaler chaque changement de signe et chaque résultat indéterminé. Ne jamais substituer une variante au calcul principal.

Reprendre tous les décrets et arrêtés, y compris individuels et sans visa, selon le [protocole documentaire](../donnees/jorf/PROTOCOLE.md). Archiver les sommaires et les textes, vérifier les numéros aux deux frontières, la continuité, les révisions, les identifiants et les dates. Toute lacune documentaire non résolue suspend le verdict. Écarter les dates d’acte égales et les parutions simultanées. Un dénominateur nul rend le critère concerné indéterminé. Publier les effectifs et les deux verdicts séparément, quel qu’en soit le sens.

Les paires partagent des actes et les actes partagent des numéros. Ces tests portent sur des propriétés descriptives d’un ensemble fini. Aucun seuil de significativité fondé sur l’indépendance des paires n’est utilisé. La saison, les jours fériés et les limites de la fenêtre peuvent affecter la réplication.

## Vérification

Depuis la racine du dépôt, choisir un nom de sortie libre. Le calcul Python compare des dates triées et utilise des fractions exactes pour la moyenne par acte. Le navigateur regroupe les actes par date et effectue une recherche par décalage. Le contrôle automatisé compare les 294 lignes exportées par le navigateur au tableau de référence.

~~~sh
python -m scripts.ordre_publication /tmp/ordres.csv
cmp /tmp/ordres.csv atlas/ordres.csv
python -m pytest tests/test_atlas.py
~~~

Pour la réplication, fournir le répertoire des tables au même format avec `--base` et la date du lundi initial avec `--debut 2027-01-04`. Les vérifications documentaires aux frontières demandent les numéros adjacents. La commande seule ne certifie pas l’exhaustivité des sources.
