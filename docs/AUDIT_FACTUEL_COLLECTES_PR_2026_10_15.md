# FRONTIÈRE — État des collectes du 15 octobre 2026

**Périmètre :** BOAMP, emplois publics, DECP. **TED retiré.** Cet examen porte sur les fichiers et différences constatés dans GitHub. Il ne constitue pas une nouvelle collecte externe ni une validation des sources officielles en direct.

## 1. État effectivement enregistré dans les manifestes

| Corpus | Fait vérifiable dans le dépôt | Dernier horodatage du bilan | Limite explicite |
|---|---|---|---|
| BOAMP | 5 127 annonces distinctes conservées ; dernier contrôle de 3 121 enregistrements valides, 32 pages réussies et 0 page échouée | 2026-10-15 14:15:29 UTC | `couverture_exhaustive_du_boamp=false` : aucune affirmation d'exhaustivité |
| Emplois publics | 268 102 variantes extraites, 266 139 références distinctes | 2026-10-12 11:09:28 UTC | `couverture_integrale_du_csv=false` : extraction partielle du fichier producteur |
| DECP | 47 fichiers documentaires, 5 643 identités acheteur–marché et 5 665 variantes documentaires | 2026-10-14 22:38:41 UTC | `deux_releves_publics_complets_sans_couverture_nationale` |

**Sources conservées :** `institutionnel/besoins_publics/etat_boamp.json`, `institutionnel/besoins_publics/manifest_offres_postes.json`, `institutionnel/decp/bilan_index_unifie.json`.

Le fait qu'un contrôle BOAMP enregistre zéro erreur de page ne démontre aucune couverture nationale exhaustive. Les 268 102 variantes d'emplois ne désignent pas 268 102 emplois actuellement ouverts. Les 5 643 identités DECP sont les marchés distincts de l'index existant, pas toutes les attributions françaises.

## Séparer exploitation et couverture documentaire

Un service Render marqué `live` prouve que la plateforme statique a été déployée ; cela ne prouve pas qu'un collecteur a tourné. Un contrôle GitHub vert atteste la réussite d'une procédure définie ; cela ne démontre pas que tous les producteurs ont répondu. L'index statique consultable expose un échantillon borné : 1 900 notices initiales et 15 000 documents répartis en 26 fichiers sur le jeu étendu constaté le 15 octobre.

Les prochaines décisions d'élargissement dépendent de cette séparation entre **archives disponibles, extraction valide, consultation publique et couverture du phénomène national**.
