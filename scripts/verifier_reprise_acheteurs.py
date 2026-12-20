"""Contrôler le nouveau relevé BOAMP avant toute interrogation administrative."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo

from scripts.auditer_identifiants_acheteurs_independants_boamp import auditer

RACINE = Path(__file__).resolve().parents[1]
REGISTRE = RACINE / "institutionnel/besoins_publics/correspondances_siret_boamp_decp_17.json"
# Les deux relevés du 20 décembre ont les mêmes 36 fiches, pièces brutes comprises.
EMPREINTE_FICHES = "d1ed43c6d14e90aecd6a2410faef318cc8b659795c6bb56a7ec21d21b6cd1f5a"


def verifier(fiches, observations):
    """Comparer aussi les preuves individuelles aux 17 références historiques."""
    brut = json.dumps(fiches, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
    if hashlib.sha256(brut).hexdigest() != EMPREINTE_FICHES:
        raise ValueError("Le relevé des 36 avis a changé. Examiner les différences avant reprise.")
    index = {x["avis_boamp"]: x for x in observations}
    retenus = {x["avis"]: x for x in fiches if x["identite_acheteur"]}
    if len(index) != 17 or len(observations) != 17 or index.keys() != retenus.keys():
        raise ValueError("Le périmètre des 17 avis diffère.")
    for cle, fiche in retenus.items():
        ref = index[cle]
        if (fiche["sha256_reponse_http"] != ref["preuves"]["sha256_reponse_boamp"]
                or fiche["identite_acheteur"] != ref["siret_acheteur_sans_schema_dans_avis"]
                or fiche["champ_identite"] != ref["preuves"]["chemin_siret_dans_avis"]):
            raise ValueError(f"Preuve BOAMP divergente pour {cle}")


def preparer(index: Path, archive: Path):
    releve = index / "releve-issues-36"
    audit = auditer(index / "echantillon-independant-technique.json", releve)
    if audit != json.loads((index / "audit-identifiants-acheteurs-36.json").read_bytes()):
        raise ValueError("Audit différent du recalcul")
    verifier(audit["avis"], json.loads(REGISTRE.read_bytes())["observations"])
    with ZipFile(archive, "x") as z:
        noms = ["rapport.json", *(x["avis"] + ".json" for x in audit["avis"])]
        for nom in sorted(noms):
            z.writestr(ZipInfo("releve-issues-36/" + nom), (releve / nom).read_bytes())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index", type=Path)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    preparer(args.index, args.archive)
