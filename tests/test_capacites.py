"""Contrôles du corpus et simulations sans données de terrain."""
from datetime import date, timedelta
import json
from shutil import copytree

import pytest

from scripts.capacites import BASE, bilan, corpus, hypotheses, qualifier


def test_couverture():
    b = bilan(corpus())
    assert (b["taches"], b["sources"]) == (9, 20)
    assert b["horloges"] == {"fait": 19, "document": 12}
    assert [len(b[k]) for k in ("deux_dates", "deux_dates_faits", "deux_dates_avec_objet")] == [9, 6, 5]
    assert b["executions_repetees"] == ["ESP", "FON", "PAY"]
    assert b["executions_pieces_distinctes"] == ["ESP", "FON"]
    assert not b["executions_producteurs_distincts"]
    assert b["retrait_piece"]["P01"] == ["ESP", "FON", "INE"]


@pytest.mark.parametrize("ancien,nouveau", [
    ("TEL01", "TEL02"), (";P01;", ";P99;"), (";P02;P01;", ";P02;P99;"),
    (";2011-03;", ";2027;"), (";document;reprise;", ";fait;reprise;"),
    ("2013-12;document", "2013-11;document"),
])
def test_integrite(tmp_path, ancien, nouveau):
    dossier = copytree(BASE, tmp_path / "c")
    p = dossier / "observations.csv"
    p.write_text(p.read_text().replace(ancien, nouveau, 1))
    with pytest.raises(ValueError):
        corpus(dossier)


def simulation(tache="PAY"):
    d = json.loads((BASE / "fiche_vierge.json").read_text())
    d.update(tache=tache, protocole="SIMULATION", debut="2025-01-01", arret="2025-12-31")
    for i, (e, j) in enumerate(zip(d["essais"], [0, 30, 75, 210], strict=True)):
        e.update(date=str(date(2025, 1, 1) + timedelta(days=j)), lot=f"L{i}", pilote=f"A{i}",
                 piece=f"P{i}", execution=True, qualite=True, delai=True, sans_appui=True,
                 controle=True, temoin=True, usage_reel=None if i == 1 else True)
    return d


@pytest.mark.parametrize("changement,attendu", [
    ({"pilote": "A0"}, "pilote_non_remplace"), ({"pilote": "A1"}, "pilote_non_remplace"),
    ({"date": "2025-03-16"}, "hors_fenetre"), ({"controle": None, "delai": False}, "non_arbitre"),
    ({"temoin": False, "qualite": False}, "comparaison_invalide"),
    ({"usage_reel": False}, "usage_non_etabli"), ({"sans_appui": None}, "incomplet"),
])
def test_indetermination(changement, attendu):
    d = simulation()
    d["essais"][2].update(changement)
    r = qualifier(d)
    assert r["etapes"]["releve"] == attendu
    assert r["verdict"] == "indetermine"


@pytest.mark.parametrize("changement", [
    {"date": "2026-01-01"}, {"lot": "L0"}, {"piece": "P0"}, {"pilote": "a0"},
    {"temoin": 1}, {"date": "20250318"}, {"etape": "routine"},
])
def test_invalides(changement):
    d = simulation()
    d["essais"][2].update(changement)
    with pytest.raises(ValueError):
        qualifier(d)


def test_hypotheses():
    assert hypotheses([])["H1"]["verdict"] == "indetermine"
    panel = [simulation(k) for k in corpus()["taches"]]
    assert all(v["verdict"] == "compatible_sur_ce_panel" for v in hypotheses(panel).values())
    with pytest.raises(ValueError):
        hypotheses(panel + [simulation()])
    d = simulation()
    assert qualifier(d)["verdict"] == "autonomie_demontree_sur_le_perimetre"
    d["essais"].pop()
    assert qualifier(d)["verdict"] == "indetermine"
    d["essais"][2]["sans_appui"] = False
    assert all(v["verdict"] == "refutee" for v in hypotheses([d]).values())
    d["essais"][0]["execution"] = False
    assert hypotheses([d])["H2"]["taches"]["PAY"] == "hors_condition"
