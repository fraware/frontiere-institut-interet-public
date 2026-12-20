"""Contrôler la distribution autonome et sa restitution hors du dépôt."""
from hashlib import sha256
import json
import subprocess
import sys
from zipfile import ZipFile

from scripts.distribuer_jorf import construire, VERSION


def test_reproduction_isolee(tmp_path):
    paquet = construire(tmp_path / "edition")
    assert paquet.name == f"frontiere-jorf-{VERSION}.zip"
    assert paquet.read_bytes() == construire(tmp_path / "copie").read_bytes()
    for ligne in (paquet.parent / "SHA256SUMS.txt").read_text().splitlines():
        empreinte, nom = ligne.split()
        assert sha256((paquet.parent / nom).read_bytes()).hexdigest() == empreinte
    with ZipFile(paquet) as archive:
        assert len([n for n in archive.namelist() if n.endswith(".csv")]) == 6
        assert {"LICENSE", "REUTILISATION.md", "LICENSES/CC-BY-4.0.txt"} <= set(archive.namelist())
        assert archive.read("bilan.json") == (paquet.parent / "bilan.json").read_bytes()
        archive.extractall(tmp_path / "decompresse")
    sortie = subprocess.check_output([sys.executable, "-I", "decompresse"], cwd=tmp_path, timeout=60)
    resultat = json.loads(sortie)
    assert resultat == json.loads((paquet.parent / "bilan.json").read_bytes())
    assert resultat["ensemble"]["dates_exploitables"] == 64
