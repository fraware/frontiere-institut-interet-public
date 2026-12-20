# Comparer les voies de mobilisation des compétences

Un service a besoin d’une simulation mardi prochain et d’une équipe capable de la refaire chaque trimestre. Il poursuit deux objectifs. Pour le premier, il suffit qu’une simulation utilisable arrive à temps. Pour le second, la question décisive se posera au trimestre suivant, lorsque les données auront changé.

L’[étude sur les délais](DELAIS_ET_PREUVES.md) montre comment dater une étape. Pour comparer des voies de mobilisation, il faut en outre établir que plusieurs solutions étaient accessibles au même service à la date du choix.

## Quatre situations à distinguer

| Voie | Point de départ documentaire | Trace à rechercher pour la tâche étudiée |
| --- | --- | --- |
| Mobilité interne | La [fiche du parcours interministériel du numérique](https://beta.gouv.fr/startups/investigation.d.un.pole.de.competences.numerique.html) présente des hypothèses sur la mobilité et des indicateurs de candidature. | Accord de l’équipe d’origine, temps dégagé, travail réalisé et accepté par le destinataire. |
| Expertise scientifique | Le [CNRS](https://www.cnrs.fr/fr/nos-defis/appui-la-decision) présente notamment l’expertise collective et l’analyse d’impact. | Question acceptée, avis remis, décision où le destinataire explicite le rôle de cet avis. |
| Achat de prestations | Deux avis des ministères sociaux portent le titre PIXEL 2026. | Pièces qui rattachent la tâche à une commande, puis à une livraison utilisée. |
| Expérimentation soutenue par un tiers | [Break Poverty](https://breakpoverty.com/notre-vision/) décrit une démarche de conception, d’expérimentation et d’adoption de solutions. | Convention, critères d’évaluation, décision de poursuite et ressources effectivement engagées par l’organisme qui reprend l’activité. |

Les pages de présentation documentent les intentions des organismes. Elles laissent ouvertes les questions d’accès, de délai et de résultat pour un service donné. Le quatrième cas sert à étudier les conditions du transfert. Son inclusion dans une comparaison de délais dépendrait de l’existence d’une tâche, d’une échéance et d’un bénéficiaire communs.

## Deux avis pour un même intitulé

L’[index du 20 décembre 2026](https://github.com/fraware/frontiere-institut-interet-public/actions/runs/50650078631) contient les avis [26-49719 du 21 mai](https://www.boamp.fr/pages/avis/?q=idweb:26-49719) et [26-50562 du 23 mai](https://www.boamp.fr/pages/avis/?q=idweb:26-50562). La requête suivante s’exécute dans le fichier SQLite de cet index.

```sql
SELECT jour, identifiant, acheteur, objet
FROM recherche
WHERE objet = 'PIXEL 2026' AND acheteur = 'Ministères sociaux'
ORDER BY jour, identifiant;
```

Le résultat mesure un nombre d’avis. Pour dénombrer les procédures, comparer les identifiants de consultation, les lots, les renvois et les éventuelles rectifications dans les pièces originales. Pour dénombrer les prestations, poursuivre jusqu’aux commandes exécutées. L’attribution et la dépense demeurent indéterminées ici.

## Protocole comparatif proposé

1. **Fixer la tâche avant le choix.** Décrire le livrable, les données accessibles, le niveau de confidentialité, l’échéance et le test d’acceptation. Dater l’accord du destinataire sur ces éléments. Enregistrer séparément les premières démarches déjà entreprises.
2. **Recenser les options accessibles.** Pour chacune, relever la compétence, le temps disponible, l’autorité qui engage les moyens et les conditions d’accès. Distinguer une option écartée pour indisponibilité, une option refusée et une option jamais examinée.
3. **Suivre toutes les demandes.** Conserver les abandons, les redéfinitions et les recours successifs. Lorsque plusieurs acteurs interviennent, attribuer à chacun la tâche constatée. Un entretien oriente la recherche d’une pièce. Le registre public distingue témoignage, document et interprétation.
4. **Mesurer deux résultats.** À l’échéance, rapporter les productions utilisées à toutes les demandes initiales. Au cycle suivant, relever celles que l’équipe a reproduites elle-même parmi les tâches récurrentes prévues dès le départ. Publier les effectifs et les observations manquantes pour chaque dénominateur.
5. **Comparer à périmètre explicite.** Séparer urgences et demandes ordinaires, tâches ponctuelles et récurrentes, accès ouvert et accès restreint. Relever le temps des agents, les paiements et les apports en nature dans des colonnes distinctes. Documenter qui finance, qui choisit les critères, qui évalue et qui décide de la publication.

Si 6 demandes sur 10 ont abouti, 2 ont été abandonnées et 2 restent de statut inconnu à l’échéance, la proportion d’usage est comprise entre 60 % et 80 %, en comptant les abandons comme échecs pour la tâche initiale. Ce calcul illustratif rend explicite ce que les deux observations manquantes changent à la conclusion.

Les services orientent parfois les cas les plus urgents vers les équipes déjà familières du problème. Une durée plus courte pour ces équipes serait compatible avec un avantage de connaissance préalable. Pour examiner cette explication, relever les collaborations antérieures et comparer les résultats à familiarité comparable. Lorsque les groupes diffèrent trop, publier les trajectoires séparément et réserver la question de l’effet causal.
