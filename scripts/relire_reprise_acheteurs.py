"""Rejouer hors réseau la collecte BOAMP et DECP du 20 décembre 2026."""
import argparse
import json
from pathlib import Path
import tempfile
from zipfile import ZipFile

from scripts import balayer_fichiers_consolides_decp as mois
from scripts import etendre_balayage_decp_sept_mois as extension
from scripts import inventorier_pieces_17_et_3_avis_boamp as pieces
from scripts import reconstituer_chaines_acheteurs_boamp_decp as chaines
from scripts.constituer_correspondances_siret_boamp_decp import construire
from scripts.verifier_reprise_acheteurs import RACINE, preparer

MANIFESTE = "107fb3c9c9dbbcd4e5434389d90a085036431e46ab79465bb12f93647a3cebcf"


def controler(racine):
    """L’empreinte du manifeste est ancrée dans la révision du programme."""
    manifeste = racine / "SHA256SUMS"
    if manifeste.is_symlink() or mois.empreinte(manifeste) != MANIFESTE:
        raise ValueError("Manifeste différent de la collecte de référence")
    for ligne in manifeste.read_text(encoding="utf-8").splitlines():
        digest, nom = ligne.split("  ", 1)
        p = racine / nom
        if p.resolve() != p or not p.is_file() or mois.empreinte(p) != digest:
            raise ValueError(f"Fichier absent ou différent du relevé : {nom}")


def relire(racine):
    racine = racine.resolve()
    controler(racine)

    def comparer(nom, valeur, date=None):
        attendu = json.loads((racine / nom).read_bytes())
        if date:
            attendu.pop(date)
            valeur.pop(date)
        if attendu != valeur:
            raise ValueError(f"Écart de recalcul pour {nom}")

    source = racine / "avis.zip"
    rapport = racine / "chaines-documentaires-17.json"
    decp = RACINE / "institutionnel/decp"
    with tempfile.TemporaryDirectory() as dossier:
        temp = Path(dossier)
        # L'archive interne est déjà vérifiée contre le manifeste de référence.
        with ZipFile(source) as z:
            z.extractall(temp)
        for nom in ("echantillon-independant-technique.json", "audit-identifiants-acheteurs-36.json"):
            (temp / nom).write_bytes((racine / nom).read_bytes())
        preparer(temp, temp / "controle.zip")
        entrees = (temp / "echantillon-independant-technique.json", temp / "releve-issues-36",
                   temp / "audit-identifiants-acheteurs-36.json", racine / "administration",
                   decp / "sonde_aife_json.json", decp / "lot_dgfip_xml.json")
        comparer(rapport.name, chaines.produire(*entrees))
        comparer("correspondances-siret-17.json", construire(*entrees))
        comparer("rapport-pieces-20.json", pieces.produire(source, rapport, racine / "lies"))
        relecture = mois.reexaminer_archive(rapport, racine / "trois-mois", temp / "relecture.json")
        comparer("relecture.json", relecture, "relecture_le")
    objectifs, provenance = mois.cibles(rapport)
    anciens, sha = extension.sources_anciennes(racine / "trois-mois")
    autres = []
    for fiche in json.loads((racine / "extension/rapport.json").read_bytes())["sources"]:
        nom = fiche["nom_fichier"]
        if nom in {f"decp-{m}.json" for m in extension.MOIS_NOUVEAUX}:
            autres.append({
                "titre": nom, "fichier": racine / "extension/fichiers-officiels" / nom,
                "ressource_id": fiche["ressource_id"], "sha_attendu": fiche["sha256_source_brute"],
                "url": fiche["url_fichier_officiel"], "taille_octets": fiche["octets_source"],
                "date_modification_declaree": fiche["date_modification_declaree"],
            })
    bilan = extension.rapprocher_et_dedoublonner(anciens, autres, objectifs, rapport_initial=sha)
    bilan["capture_des_cibles_sha256"] = provenance["sha256_rapport_chainage"]
    attendu = json.loads((racine / "extension/rapport.json").read_bytes())
    attendu.pop("execute_le")
    if attendu != bilan:
        raise ValueError("Écart de recalcul sur sept mois")
    return bilan["statistiques"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dossier", type=Path)
    print(json.dumps(relire(parser.parse_args().dossier), ensure_ascii=False))
