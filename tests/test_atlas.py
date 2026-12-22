"""Contrôles des données distribuées et des dénominateurs de l’atlas."""
import base64
import gzip
import json

from scripts import atlas


def lecture(nom):
    texte = (atlas.SITE / "atlas" / (nom + ".js")).read_text("ascii")
    code = texte.removeprefix(f'window.atlasData.{nom}="').removesuffix('";\n')
    return json.loads(gzip.decompress(base64.b64decode(code, validate=True)))


def test_carte():
    d = lecture("carte")
    assert d == atlas.carte()
    assert len({r[0] for r in d["rows"]}) == len(d["rows"]) == 4767
    assert sum(bool(r[3]) for r in d["rows"]) == 4047
    assert len(d["points"]) == 266
    assert sum(r[3] == "75056" for r in d["rows"]) == 799


def test_reseaux():
    for nom, calcul, mentions, paires in [
        ("liens", atlas.hierarchie, 12234, 12233),
        ("achats", atlas.contrats, 8582, 5332),
    ]:
        d = lecture(nom)
        assert d == calcul()
        assert len(d["arcs"]) == mentions
        assert len({(a, b) for a, b, *_ in d["arcs"]}) == paires
    assert d["audit"] == {"attribue": 17331, "lignes": 19359}
    assert all(a != b and len(a) == len(b) == 9 for a, b, *_ in d["arcs"])


def test_delais():
    lignes = lecture("delais")
    assert lignes == atlas.delais()
    assert len({r["id"] for r in lignes}) == 91
    assert len(lignes) == 92
    assert all(r["g"] >= 0 for r in lignes)
    dates = [r for r in lignes if not r["manque"]]
    assert len(dates) == 64
    for seuil, compte in [(30, [7, 7]), (180, [36, 30])]:
        assert [sum(atlas.ecart(max(r["dates"]), r[fin]) <= seuil for r in dates)
                for fin in ("acte", "pub")] == compte


def test_autonome(tmp_path):
    fichier = tmp_path / "atlas.html"
    atlas.autonome(fichier)
    page = fichier.read_text(encoding="utf-8")
    assert "<script src" not in page
    assert page.count("window.atlasData.") == 4
