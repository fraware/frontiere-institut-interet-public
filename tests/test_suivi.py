"""Contrôles du suivi sans requête réseau ni essai de terrain."""
from datetime import date
from pathlib import Path

import pytest

from scripts.suivi import decaler, donnees, lire, page, pertes


def test_reproduction():
    d, g = donnees()
    assert len(g) == len({(r["cas"], r["mois"]) for r in g}) == 200
    assert all(not r["perte_min"] and not r["perte_max"] for r in g)
    assert [{k: str(v) for k, v in x.items()} for x in g] == lire("echeances")
    assert [{k: str(v) for k, v in x.items()} for x in d["episodes"]] == lire("episodes")
    assert page(d) == Path("site_frontiere/suivi.html").read_text(encoding="utf-8")
    assert sum(t["pluralite"] for t in d["taches"].values()) == 40
    for fichier in ("complements", "recherche", "eau"):
        assert all(r["url"].startswith("https://") for r in lire(fichier))
    assert len(lire("relances")) == 13


def test_temporalite():
    d, _ = donnees()
    assert len(d["episodes"]) == 39
    suites = [x for x in d["episodes"] if x["faits"] or x["complement_apres"]
              or (x["recherche"] == "après" and x["nature"] == "fait")]
    assert len(suites) == 17 and len({x["cas"] for x in suites}) == 16
    assert sum(x["horloge"] == "fait" for x in suites) == 12
    assert next(x for x in d["episodes"] if x["cas"] == "SIU")["recherche"] == "chevauchement"
    assert decaler(date(2024, 2, 29), 12) == date(2025, 2, 28)
    assert not d["taches"]["SAR"]["ancre"]


def test_contrastes():
    d, _ = donnees()
    assert d["jours"] == [5, 9, 8, 17, 12]
    assert len(lire("revisions")) == 128
    assert len(d["eau"]) == len({(r["cas"], r["annee"]) for r in d["eau"]}) == 17
    assert d["ecarts"] == [
        ["BOR", 2022, -.1, .4], ["BOR", 2023, 0, -.4], ["BOR", 2024, None, None],
        ["LYO", 2022, 0, .4], ["LYO", 2023, -.2, -.3], ["LYO", 2024, None, None]]


def test_bornes():
    assert pertes([]) is None
    assert pertes([None]) == (0, 1)
    assert pertes([True, False, None, True]) == (.25, .5)
    assert pertes([False, True]) == (.5, .5)
    with pytest.raises(ValueError):
        pertes([1])
