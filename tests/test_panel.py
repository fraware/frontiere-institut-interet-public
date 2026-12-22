"""Contrôles des critères temporels et de la publication des cinquante dossiers."""
from itertools import combinations
from pathlib import Path
from shutil import copytree

import pytest

from scripts.capacites import corpus, hypotheses
from scripts.panel import PANEL, bilan, couverture, disjoints, page, panel, periode


def test_separation():
    data = panel()
    assert len(data["taches"]) == 50
    assert {k for k, t in data["taches"].items() if t["initial"]} == set(corpus()["taches"])
    assert len(hypotheses([])["H2"]["taches"]) == 9
    assert len(corpus()["observations"]) == 31
    assert not any("indices" in o for o in corpus()["observations"])


def test_seuils():
    data = panel()
    b = bilan(data)
    assert b["sources"] == 70
    assert b["horloges"] == {"fait": 102, "document": 23, "jalon": 20}
    assert [len(v) for v in b["couverture"].values()] == [50, 34, 13, 8]
    assert b["couverture"]["producteurs"] == ["FAC", "INE", "LOU", "MAN", "ONP", "PNJ", "SCR", "TRA"]
    assert {k: len(v) for k, v in b["episodes"].items()} == {
        "arret": 19, "echec": 8, "retour": 5, "perte": 3, "transfert": 9}
    assert b["episodes"]["perte"] == ["EPR", "FCR", "SOC"]
    assert set(b["episodes"]["arret"]) & set(b["episodes"]["transfert"]) == {"API", "AVR", "LOU", "PAC"}
    assert {k: v["autre_producteur"] for k, v in b["suites"].items()} == {
        "documentation": ["SCR"], "infrastructure": ["PNJ"], "transmission": [], "personne": []}
    assert b["retrait_producteur"]["beta.gouv.fr"]["faits"] == 25
    assert b["retrait_producteur"]["Cour des comptes"]["faits"] == 26
    assert not couverture(data, data["sources"].keys())["toutes"]
    assert "MAN" not in couverture(data, ["P42"])["faits"]


def test_intervalles():
    assert periode("2024-02") == ("2024-02-01", "2024-02-29")
    assert periode("2026")[1] == "2026-12-22"
    for s in ("2026-12-23", "2021-02-29", "2014-00", "202"):
        with pytest.raises(ValueError):
            periode(s)
    data = panel()
    faits = [o for o in data["taches"]["DOS"]["observations"] if o["horloge"] == "fait"]
    assert len(faits) == 2 and not disjoints(*faits)
    for k in couverture(data)["producteurs"]:
        obs = data["taches"][k]["observations"]
        assert any(a["horloge"] == b["horloge"] == "fait" and disjoints(a, b)
                   and data["sources"][a["source"]]["producteur"] != data["sources"][b["source"]]["producteur"]
                   for a, b in combinations(obs, 2))


@pytest.mark.parametrize("fichier,a,b", [
    ("observations", "P21", "P99"), ("observations", "P62", "P62;"),
    ("observations", "URB01", "URB02"), ("observations", "jalon", "incertain"),
    ("taches", "URB", "FAC"), ("indices", "VAP02", "XYZ99"),
    ("indices", "alerte", "succes"), ("sources", "https:", "http:"),
    ("codage_initial", "FCR02", "FCR99"), ("observations", "arret", "PERTE"),
])
def test_rejet(tmp_path, fichier, a, b):
    base = copytree(PANEL, tmp_path / "panel")
    p = base / (fichier + ".csv")
    texte = p.read_text(encoding="utf-8")
    assert a in texte
    p.write_text(texte.replace(a, b, 1), encoding="utf-8")
    with pytest.raises(ValueError):
        panel(base)


def test_page():
    fichier = Path(__file__).resolve().parents[1] / "site_frontiere" / "trajectoires.html"
    assert fichier.read_text(encoding="utf-8") == page(panel())
