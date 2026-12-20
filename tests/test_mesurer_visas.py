"""Cas limites du calcul sur les dates des avis et des actes."""
from itertools import product

import pytest

from scripts.mesurer_visas import ordre, resumer


def test_seuil_egalite_avis_multiples_et_date_inconnue():
    cas = {"id": "a", "acte": "2024-03-01", "publication": "2024-03-02",
           "dates": ["2024-01-30", "2024-01-31"], "incertain": False}
    lignes = [cas, {**cas, "id": "b", "dates": []}, {**cas, "id": "c", "incertain": True}]
    r = resumer(lignes)
    assert r["mediane_avis_acte"] == 30
    assert r["bornes_nombre_acte"] == [1, 3]
    assert r["bornes_nombre_publication"] == [0, 2]
    assert r["franchissements"] == ["a"]
    assert resumer(lignes, premier=True)["acte_au_seuil"] == 0
    assert resumer([])["mediane_avis_acte"] is None
    with pytest.raises(ValueError):
        resumer([{**cas, "dates": ["2024-03-02"]}])


def test_ordre_strict_et_egalites():
    def acte(i, d, p):
        return {"id": i, "acte": d, "publication": p}

    cas = [acte("a", 1, 5), acte("b", 1, 2), acte("c", 2, 4), acte("d", 3, 4)]
    assert ordre(cas[::-1]) == ordre(cas)
    assert ordre(cas)["effectifs"] == {
        "actes_simultanes": 1, "publications_simultanees_seules": 1,
        "inversions": 2, "ordre_conserve": 2,
    }


def test_bornes_atteignables_sur_petits_intervalles():
    for b, a, retard in product(range(6), repeat=3):
        d = a + retard
        durees = {u - debut for debut in range(-b, 1) for u in range(a, d + 1)}
        assert durees == set(range(a, d + b + 1))


def test_dates_partielles_et_franchissement():
    from scripts.mesurer_visas import bornes, medianes_possibles

    a = {"incertain": True, "dates": ["2026-01-21"], "acte": "2026-01-31",
         "publication": "2026-02-02"}
    assert medianes_possibles([a]) == [0, 10]
    assert bornes([a], 30) == [0, 0]
    assert bornes([a], 10) == [0, 1]
    assert bornes([{**a, "incertain": False}], 10) == [1, 1]
    assert bornes([{**a, "dates": []}], 30) == [0, 1]
    assert bornes([{**a, "publication": a["acte"]}], 10) == [0, 0]


def test_cohorte_jorf():
    from pathlib import Path
    from scripts.mesurer_visas import bilan

    r = bilan(Path(__file__).resolve().parents[1] / "donnees/jorf")
    assert (r["textes"], r["avec_visa"], r["actes_retenus"], r["clauses"]) == (2414, 1215, 91, 123)
    assert r["actes"] == {"DECRET": 316, "ARRETE": 1220}
    assert r["ensemble"]["bornes_nombre_acte"] == [7, 35]
    assert r["ensemble"]["mediane_avis_acte"] == 178.5
    assert r["ensemble"]["dates_exploitables"] == 64
    assert r["ensemble"]["franchissements"] == []
    assert r["seuils"][30]["bornes_franchissements"] == [0, 28]
    assert r["organismes"]["HAS"]["bornes_mediane_dernier_avis"] == [79, 679]
    assert r["organismes"]["CNEN"]["mediane_avis_acte"] == 51.5
    assert r["retraits_par_organisme"]["CNEN"]["CNEN_2026-11-05"]["mediane_avis_acte"] == 90
    assert r["ordre_actes"]["effectifs"]["inversions"] == 141710
    assert sum(r["ordre_actes"]["effectifs"].values()) == 1536 * 1535 // 2


def test_reperage_et_dates_coordonnees():
    from scripts.extraire_visas import clauses, dates, reperer

    assert list(clauses("Vu la saisine de la CNIL le 22 mars 2026 ;")) == []
    assert reperer("Vu l’avis de la commission de la transparence") == ["HAS"]
    assert dates("les avis du 2 juillet et du 23 juillet 2026") == ["2026-07-02", "2026-07-23"]
    assert dates("1er août 2026 et 01/08/2026") == ["2026-08-01"]
