"""Contrôles sur cas synthétiques, distincts des dossiers historiques."""
from datetime import date
from itertools import product
from pathlib import Path

import pytest

from scripts.releve import (BRAS, E, I, ISSUES, S, analyser, bilan, comparer,
                            page, reprise, sans_doublons)
from scripts.panel import PANEL
import csv


def test_reproduction():
    d = bilan()
    assert d["bascules"] == [546, 638]
    assert d["durees"] == [154, 184]
    assert d["horizons"][1]["debut"] == "2025-04-01"
    assert d["horizons"][1]["fin"] == "2025-04-30"
    assert sum(date(2025, 4, j) <= date(2025, 4, 3) for j in range(1, 31)) == 3
    assert len(d["lignes"]) == 50 and len(d["lectures"]) == 11
    assert [sum(bool(x[k]) for x in d["lignes"])
            for k in ("transmission", "personne", "infrastructure", "perte")] == [4, 5, 13, 3]
    assert {x["cas"] for x in d["lignes"] if x["personne"] or x["transmission"]
            or x["perte"] or x["cas"] == "TEL"} == set(d["lectures"])
    with (PANEL.parent / "releve/reperage.csv").open(encoding="utf-8") as f:
        assert list(csv.DictReader(f, delimiter=";")) == d["lignes"]
    assert page(d) == Path("site_frontiere/releve.html").read_text(encoding="utf-8")


@pytest.mark.parametrize("issues", list(product(ISSUES, repeat=4)))
def test_retraits(issues):
    r = comparer(*issues)
    for i, champ in [(2, "releve"), (3, "retrait")]:
        if issues[0] != "réussi" or issues[i] == "inconnu":
            assert r[champ] == I
        else:
            assert r[champ] == (S if issues[i] == "réussi" else E)


def test_cohorte():
    p = dict(zip(BRAS, ["réussi", "échoué", "réussi", "échoué"]))
    p.update(admissible=True, lots=list("ABCD"))
    a = dict(service="A", paire=p, reconstitution=None)
    b = dict(service="B", paire=None, reconstitution=None)
    r = analyser([a, b])
    assert r["releve"]["succes"] == 1
    assert r["retrait"]["echecs_min"] == 1 and r["retrait"]["echecs_max"] == 2
    assert analyser([dict(a, paire=dict(p, admissible=False))])["retrait"]["inconnus"] == 1
    for v in ([], [a, a], [a, dict(b, paire=p)], [dict(a, paire=dict(p, seul=True))]):
        with pytest.raises(ValueError):
            analyser(v)
    with pytest.raises(ValueError):
        sans_doublons([("A", 1), ("A", 2)])


def calcul(controles, fin="2025-06-01", valide=True):
    return reprise("2025-01-01", "2025-06-01",
                   [dict(date="2025-" + j, issue=x) for j, x in controles],
                   dict(heures_internes=120, heures_externes=None, depenses_centimes=0), valide, fin)


def test_retour():
    r = calcul([("01-05", "échoué"), ("01-21", "réussi"), ("01-29", "inconnu"),
                ("02-01", "réussi"), ("03-03", "réussi"), ("05-01", "échoué")], "2025-03-03")
    assert (r["dernier_echec_j"], r["premier_succes_confirme_j"], r["confirmation_j"]) == (4, 31, 61)
    assert r["echec_apres_confirmation"]
    assert r["ressources"]["heures_externes"] is None
    assert calcul([])["confirmation_j"] is None
    assert calcul([("02-01", "réussi"), ("03-02", "réussi")])["confirmation_j"] is None
    for essais in ([("01-01", "réussi")], [("07-01", "réussi")],
                   [("02-01", "réussi"), ("02-01", "échoué")],
                   [("02-01", "réussi"), ("03-03", "réussi")]):
        with pytest.raises(ValueError):
            calcul(essais)
    with pytest.raises(ValueError):
        calcul([], valide=False)
