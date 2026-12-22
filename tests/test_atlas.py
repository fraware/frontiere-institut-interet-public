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
    assert page.count("window.atlasData.") == 7


def test_ordres():
    import csv
    from scripts.ordre_publication import mesures, population, comparaison, replication
    actes = population()
    assert len(actes) == 1536
    assert lecture("temps") == actes
    calcul = list(mesures(actes))
    with (atlas.ROOT / "atlas/ordres.csv").open(encoding="utf-8") as flux:
        rows = list(csv.reader(flux))[1:]
    assert rows == [list(map(str, r)) for r in calcul]
    for i in range(0, len(rows), 7):
        groupe = calcul[i:i + 7]
        for k in (3, 4, 5):
            assert sum(r[k] for r in groupe[:4]) == groupe[4][k]
            assert groupe[4][k] + groupe[5][k] == groupe[6][k]
        assert groupe[5][5] == 0
    assert calcul[6][3:] == (18334, 38466, 9149)
    n, paires, poids = comparaison(actes)
    assert n == 1004 and paires[1] > paires[0] and poids[1] < poids[0]
    from fractions import Fraction
    assert paires == (Fraction(9311, 41939), Fraction(12216, 44202))
    dates = {x[2] for x in actes}
    assert len(dates) == 24
    for jour in dates:
        _, _, taux = comparaison([x for x in actes if x[2] != jour])
        assert taux[0] > taux[1]
    assert replication(actes, calcul) == (True, True)
    assert replication([], list(mesures([]))) == (None, None)
    assert comparaison([]) == (0, (), ())


def test_preuves():
    from collections import Counter
    from scripts.atlas_preuves import preuves
    rows = lecture("preuves")
    assert rows == preuves()
    assert len({x["id"] for x in rows}) == len(rows) == 45
    assert len({x["dossier"] for x in rows}) == 10
    assert Counter(x["mode"] for x in rows) == {"passage": 39, "extrait": 4, "mixte": 2}
    urls = Counter(x["pieces"][0]["url"] for x in rows)
    assert len(urls) == 27 and sum(v for v in urls.values() if v > 1) == 26
    assert len({p["url"] for x in rows for p in x["pieces"]}) == 35
    assert {x["id"] for x in rows if x["rectifie"]} == {"S001-E02", "S016-E01"}
    assert {x["id"] for x in rows if x["controle"] and x["mode"] == "extrait"} == {"S016-E01", "S018-E04", "S042-E08"}
    guide = (atlas.ROOT / "docs/CHRONOLOGIES.md").read_text(encoding="utf-8")
    for x in rows:
        fiche = guide.split("### " + x["id"] + " · ")[1].split("### ")[0]
        assert all(x[k] in fiche for k in ("date", "fait", "observation", "limite"))
        assert all(p["url"] in fiche for p in x["pieces"])
    assert sum(bool(a["controle"]) for a in rows) == 8
    non_confirmes = [x for x in rows if all(p["acces"] == "acces_non_confirme" for p in x["pieces"])]
    assert len(non_confirmes) == 7
    assert [x["id"] for x in non_confirmes if not x["controle"]] == ["S038-E10"]


def test_corpus_capacites():
    assert lecture("capacites") == atlas.corpus()
