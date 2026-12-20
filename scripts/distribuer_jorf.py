"""Construire et tester la distribution légère de l'étude, sans les XML nominatifs."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import posixpath
import re
import subprocess
import sys
import tempfile
import tomllib
from zipfile import ZipFile, ZipInfo

from scripts.mesurer_visas import bilan

RACINE = Path(__file__).resolve().parents[1]
VERSION = tomllib.loads((RACINE / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
FICHIERS = (
    "CITATION.cff", "LICENSE", "LICENSES/CC-BY-4.0.txt", "REUTILISATION.md",
    "docs/DELAIS_AVIS_JORF.md", "scripts/extraire_visas.py", "scripts/mesurer_visas.py",
    "donnees/jorf/README.md", "donnees/jorf/PROTOCOLE.md", "donnees/jorf/lots.txt",
    "donnees/jorf/citations.csv", "donnees/jorf/empreintes.csv", "donnees/jorf/textes.csv",
    "donnees/jorf/sommaires.csv", "donnees/jorf/hors_sommaires.csv", "donnees/jorf/variations.csv",
)
ENTREE = b"""import json
from pathlib import Path
import sys
import zipfile
from scripts.mesurer_visas import bilan

if Path(sys.argv[0]).is_dir():
    resultat = bilan(Path(sys.argv[0]) / "donnees/jorf")
else:
    with zipfile.ZipFile(sys.argv[0]) as archive:
        resultat = bilan(zipfile.Path(archive, "donnees/jorf/"))
print(json.dumps(resultat, indent=2))
"""


def contenu(nom):
    """Diriger les liens externes au paquet vers la version exacte du dépôt."""
    brut = (RACINE / nom).read_bytes()
    if not nom.endswith(".md"):
        return brut

    def lien(m):
        cible = m[1]
        if cible.startswith(("https://", "http://", "#")):
            return m[0]
        chemin = posixpath.normpath(posixpath.join(posixpath.dirname(nom), cible))
        if chemin.split("#")[0] in FICHIERS:
            return m[0]
        return f"](https://github.com/fraware/frontiere-institut-interet-public/blob/v{VERSION}/{chemin})"

    return re.sub(r"\]\(([^)]+)\)", lien, brut.decode()).encode()


def construire(sortie):
    """Produire des octets stables et comparer le résultat isolé au calcul du dépôt."""
    sortie.mkdir(parents=True, exist_ok=True)
    reference = bilan(RACINE / "donnees/jorf")
    resultat = (json.dumps(reference, indent=2) + "\n").encode()
    archive = sortie / f"frontiere-jorf-{VERSION}.zip"
    elements = {nom: contenu(nom) for nom in FICHIERS}
    elements.update({"__main__.py": ENTREE, "scripts/__init__.py": b"", "bilan.json": resultat})
    with ZipFile(archive, "w") as z:
        for nom, donnees in sorted(elements.items()):
            info = ZipInfo(nom)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, donnees)
    with tempfile.TemporaryDirectory() as dossier:
        obtenu = subprocess.check_output([sys.executable, "-I", str(archive.resolve())],
                                         cwd=dossier, timeout=60)
        if json.loads(obtenu) != json.loads(resultat):
            raise ValueError("Le résultat du paquet diffère de celui des tables sources")
    fichier = sortie / "bilan.json"
    fichier.write_bytes(resultat)
    (sortie / "SHA256SUMS.txt").write_bytes("".join(
        f"{sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in (archive, fichier)
    ).encode())
    return archive


if __name__ == "__main__":
    analyse = argparse.ArgumentParser(description=__doc__)
    analyse.add_argument("sortie", type=Path)
    print(construire(analyse.parse_args().sortie))
