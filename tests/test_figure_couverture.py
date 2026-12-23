"""Vérifier la figure de présentation contre les données et le texte du dépôt."""
from xml.etree import ElementTree

from scripts.figure_couverture import SORTIE, figure


def test_couverture_documentaire():
    dessin = figure()
    assert SORTIE.read_text(encoding="utf-8") == dessin
    cases = ElementTree.fromstring(dessin).findall(".//{*}rect")[1:]
    assert len(cases) == 200
    lignes = [cases[i:i + 50] for i in range(0, 200, 50)]
    codes = [c[0].text for c in lignes[0]]
    assert len(set(codes)) == 50
    for ligne, effectif in zip(lignes, (50, 34, 13, 8), strict=True):
        assert [c[0].text for c in ligne] == codes
        assert sum(c.get("fill") == "#171717" for c in ligne) == effectif
