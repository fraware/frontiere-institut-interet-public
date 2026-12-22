"""Contrôles des figures et recoupements sur les dates de chaque paire."""
from datetime import date
from hashlib import sha256
from itertools import combinations
import json
import re
import struct
from xml.etree import ElementTree

from scripts.figures import OUT, ROOT, NAMES, charger, inversions, planches


def test_planches_publiees():
    manifeste = json.loads((OUT / "png/empreintes.json").read_text())
    assert set(manifeste) == set(NAMES)
    for nom, svg in zip(NAMES, planches(), strict=True):
        vecteur = (OUT / f"{nom}.svg").read_bytes()
        assert vecteur == svg.encode()
        dessin = ElementTree.fromstring(vecteur)
        assert dessin.findtext("{*}desc") and dessin.findtext("{*}title")
        png = (OUT / "png" / f"{nom}.png").read_bytes()
        assert struct.unpack(">II", png[16:24]) == (2400, 1920)
        assert manifeste[nom] == {"svg": sha256(vecteur).hexdigest(), "png": sha256(png).hexdigest()}


def test_paires_sans_agregation():
    _, actes, _ = charger(ROOT / "donnees/jorf")
    lignes = sorted((date.fromisoformat(x["acte"]), date.fromisoformat(x["publication"]))
                    for x in actes.values())
    strictes = simultanees = inversees = maximum = 0
    for (a, p), (b, q) in combinations(lignes, 2):
        if (b-a).days == 1:
            strictes += p != q
            simultanees += p == q
            inversees += p > q
            maximum = max(maximum, (p-q).days)
    assert (strictes, simultanees, inversees, maximum) == (56800, 9149, 18334, 23)
    groupes = inversions(actes.values())
    assert sum(g[1] for g in groupes) == 141710
    assert sum(g[-1] for g in groupes) == 946238
    assert sum(g[0] for g in groupes) == 44762
    lignes_table = (OUT / "README.md").read_text(encoding="utf-8").splitlines()
    tableau = [list(map(lambda x: int(x.replace(" ", "")), l.split("|")[2:5]))
               for l in lignes_table if re.match(r"^\| \d", l)]
    assert tableau == [[g[-1], g[0], g[1]] for g in groupes]


def test_liens_galerie():
    for lien in re.findall(r"\]\(([^)]+)\)", (OUT / "README.md").read_text(encoding="utf-8")):
        if not lien.startswith(("https://", "#")):
            assert (OUT / lien.split("#")[0]).exists(), lien
