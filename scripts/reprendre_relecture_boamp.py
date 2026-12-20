"""Reconstitue les deux dossiers de lecture depuis un index BOAMP extrait."""
import argparse
import hashlib
import json
import re
import tempfile
from pathlib import Path
from zipfile import ZipFile, ZipInfo

from scripts.preparer_relecture_issues_boamp import CORPUS, preparer


def reprendre(index: Path, sortie: Path) -> dict:
    """Normalise les métadonnées ZIP et conserve les octets de chaque réponse."""
    fichiers = []
    for tirage, dossier, _, nombre in CORPUS:
        noms = sorted(p.name for p in (index / dossier).glob("*.json")
                      if re.fullmatch(r"[0-9]{2}-[0-9]{3,8}\.json", p.name))
        if len(noms) != nombre:
            raise ValueError(f"{dossier} attend {nombre} réponses, reçu {len(noms)}")
        fichiers.extend([tirage, dossier + "rapport.json"])
        fichiers.extend(dossier + nom for nom in noms)
    with tempfile.TemporaryDirectory() as temporaire:
        archive = Path(temporaire) / "corpus-60.zip"
        with ZipFile(archive, "w") as cible:
            for nom in sorted(fichiers):
                chemin = index / nom
                if not chemin.resolve().is_relative_to(index.resolve()):
                    raise ValueError(f"Chemin extérieur au relevé : {nom}")
                cible.writestr(ZipInfo(nom), chemin.read_bytes())
        bilan = preparer(archive, sortie)
        bilan["sha256_archive_normalisee"] = hashlib.sha256(archive.read_bytes()).hexdigest()
        return bilan


if __name__ == "__main__":
    analyse = argparse.ArgumentParser(description=__doc__)
    analyse.add_argument("--index", type=Path, required=True)
    analyse.add_argument("--sortie", type=Path, required=True)
    options = analyse.parse_args()
    print(json.dumps(reprendre(options.index, options.sortie), ensure_ascii=False))
