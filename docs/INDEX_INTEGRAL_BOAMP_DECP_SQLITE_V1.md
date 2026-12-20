# FRONTIÈRE — Recherche intégrale BOAMP–DECP dans SQLite

## Ce qui a été construit

Le nouveau programme scripts/indexer_commande_publique_sqlite.py reprend
l'index contractuel existant et lui ajoute les archives BOAMP, dans une
base unique et locale, indexée avec SQLite FTS5.

Périmètre contrôlé le 20 décembre 2026 avec les archives de la révision `8b4c6b0` · **6 297 avis BOAMP**, **5 946 attestations
contractuelles DECP**, **5 643 identités de marché**, **5 665 variantes
documentaires**, et **47 fichiers sources AIFE/DGFiP**. Ce sont les
effectifs des relevés archivés, sans revendication de couverture nationale.

## Invariants de provenance et d'identité

L'index DECP réutilise scripts/consolider_attributions_decp.py : il distingue
les identités (SIRET acheteur, numéro de marché), leurs variantes, les
attestations et les fichiers sources. Les reprises de mêmes données ne
créent ni nouveaux marchés ni avenants contractuels supposés.

Le BOAMP conserve chaque avis individuellement par son numéro officiel,
son texte déclaré, son acheteur, sa date de parution, sa catégorie,
son échéance si déclarée et son état exact (initial, rectificatif,
modification, annulation). Une échéance n'établit pas le statut actuel
d'une consultation.

Les avis BOAMP dépourvus de SIRET proprement attesté ne sont jamais
rattachés automatiquement à un acheteur DECP par similitude de nom
ou d'objet. La consultation intersources ne démontre aucune identité
contractuelle ni besoin public non satisfait.

## Reconstruction et contrôles

La construction s'effectue sans réseau, dans un dossier temporaire.
Elle refuse les fichiers incomplets, les formats inattendus, les avis
BOAMP répétés, les URL non officielles, les dates impossibles et les
contradictions avec le bilan DECP déjà archivé. Les trois empreintes
SHA-256 des fichiers sources sont incluses dans la base.

Les index textuels, les clés étrangères, l'intégrité SQLite et les
décomptes d'identités/variantes sont contrôlés avant publication
atomique. Une base existante reste inchangée si la reconstruction
échoue. L'option --remplacer autorise explicitement une nouvelle version.

## Utilisation (Python 3.11+, SQLite FTS5)

    python -m scripts.indexer_commande_publique_sqlite construire --base /tmp/commande.sqlite3
    python -m scripts.indexer_commande_publique_sqlite bilan --base /tmp/commande.sqlite3
    python -m scripts.indexer_commande_publique_sqlite rechercher --base /tmp/commande.sqlite3 --expression "quantique"
    python -m scripts.indexer_commande_publique_sqlite rechercher --base /tmp/commande.sqlite3 --identifiant 26-100001
    python -m scripts.indexer_commande_publique_sqlite rechercher --base /tmp/commande.sqlite3 --siret 21590271900016
    python -m scripts.indexer_commande_publique_sqlite rechercher --base /tmp/commande.sqlite3 --source decp --identifiant 21590271900016/2025026000000000
    python -m pytest -q tests/test_indexer_commande_publique_sqlite.py

Le texte est interrogé par mots littéraux, les paramètres SQL sont
bornés et les dates sont distinctes selon la provenance. Les résultats
sont paginés par 100 au maximum. Le nombre total d'identités et la
sélection effective sont conservés séparément.

## Contrôle de concordance

    python -m scripts.indexer_commande_publique_sqlite bilan --base /tmp/commande.sqlite3 > /tmp/bilan-commande.json
    python scripts/verifier_bilans_index_ci.py --bilan-commande /tmp/bilan-commande.json

Le contrôle compare la base reconstruite aux annonces et au bilan contractuel de la même révision. Il distingue les variantes, les attestations et les identités de marché. Un changement du nombre d’avis est recevable si le décompte de l’archive concorde avec celui de la base. La couverture nationale et les liens effectifs entre consultations et marchés relèvent d’une vérification distincte.
