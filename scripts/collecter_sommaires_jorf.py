"""Conserver, en ordre de diffusion, les sommaires et versions XML de la DILA."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import tarfile
import time
from urllib.request import urlopen
from zipfile import ZIP_DEFLATED, ZipFile

BASE = "https://echanges.dila.gouv.fr/OPENDATA/JORF/"
LOTS = Path(__file__).resolve().parents[1] / "donnees/jorf/lots.txt"


def charger(nom, destination):
    if not re.fullmatch(r"JORF_2026\d{4}-\d{6}\.tar\.gz", nom):
        raise ValueError(nom)
    with urlopen(BASE + nom, timeout=90) as reponse:
        if reponse.geturl() != BASE + nom:
            raise ValueError("Adresse modifiée")
        brut = reponse.read(64_000_001)
    if len(brut) > 64_000_000:
        raise ValueError("Volume inattendu")
    destination.write_bytes(brut)


def collecter(dossier):
    dossier.mkdir(parents=True, exist_ok=True)
    bilan = []
    with ZipFile(dossier / "sources.zip", "x", ZIP_DEFLATED) as z:
        for i, nom in enumerate(LOTS.read_text().splitlines()):
            fichier = dossier / nom
            if not fichier.exists():
                for tentative in range(3):
                    try:
                        charger(nom, fichier)
                        break
                    except OSError:
                        if tentative == 2:
                            raise
                        time.sleep(3 * (tentative + 1))
            lignes = []
            with tarfile.open(fichier, "r|gz") as t:
                for entree in t:
                    if not entree.isfile():
                        continue
                    chemin = entree.name
                    if not (re.search(r"/JORF(?:TEXT|CONT)\d+\.xml$", chemin)
                            or "supprim" in chemin.lower()):
                        continue
                    if entree.size > 25_000_000:
                        raise ValueError("Pièce trop volumineuse")
                    z.writestr(f"{i}/{len(lignes)}", t.extractfile(entree).read())
                    lignes.append(chemin)
            bilan.append({"lot": nom, "sha256": hashlib.sha256(fichier.read_bytes()).hexdigest(),
                          "chemins": lignes})
            print(nom, len(lignes), flush=True)
        z.writestr("inventaire.json", json.dumps(bilan, ensure_ascii=False))
    if not any(x["chemins"] for x in bilan):
        raise ValueError("Aucun texte extrait")


if __name__ == "__main__":
    analyse = argparse.ArgumentParser(description=__doc__)
    analyse.add_argument("dossier", type=Path)
    collecter(analyse.parse_args().dossier)
