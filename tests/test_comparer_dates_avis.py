"""Contrôles des rangs, des égalités et des rattachements d’actes."""
import json
from itertools import combinations
from datetime import date

import pytest

from scripts.comparer_dates_avis import DONNEES, analyser, bilan, comparer_actes


def test_ordres_et_retraits():
    resultats = bilan()
    assert set(resultats) == {"2024", "2025"}
    for an, n, med, inversions, egaux in [("2024", 10, 6.5, 6, 4), ("2025", 7, 7, 0, 7)]:
        r = resultats[an]
        assert len(r["jours"]) == n and r["mediane"] == med
        assert r["meme_jour_avis"] == egaux
        assert len(r["inversions"]) == inversions
        assert r["ordre_conserve"] + egaux + inversions == n*(n-1)//2
        # Calcul indépendant par le signe du produit des écarts, sans tri.
        lignes = [x for x in json.loads(DONNEES.read_bytes()) if x["avis"].startswith(an)]
        def ecart(i, j, champ):
            return (date.fromisoformat(i[champ]) - date.fromisoformat(j[champ])).days
        assert sum(ecart(i,j,"avis") * ecart(i,j,"mise_en_ligne") < 0
                   for i, j in combinations(lignes, 2)) == inversions
        assert analyser(lignes)["inversions"] == analyser(lignes[::-1])["inversions"]
    cle = "2024.0063/AC/SEVOQSS"
    r = resultats["2024"]
    assert r["annee_de_publication_differente"] == [cle]
    assert [k for k, n in r["inversions_apres_retrait"].items() if not n] == [cle]
    assert r["jours"][cle] == 105
    assert r["projets"][cle] == {
        "avis_vers_acte": 85, "mise_en_ligne_vers_acte": -20, "mise_en_ligne_vers_jo": -9,
    }
    assert r["projets"]["2024.0060/AC/SED"] is None
    assert sorted(x["avis_vers_acte"] for x in resultats["2025"]["projets"].values()) == [4, 9, 48]


def test_egalite_diffusion_et_rejets():
    a, b = json.loads(DONNEES.read_bytes())[:2]
    a["mise_en_ligne"] = b["mise_en_ligne"]
    assert analyser([a, b])["meme_jour_publication_seulement"] == 1
    for champ in ("reference", "url"):
        with pytest.raises(ValueError, match="double"):
            analyser([a, {**b, champ: a[champ]}])
    with pytest.raises(ValueError, match="Chronologie"):
        analyser([a, {**b, "mise_en_ligne": "2023-12-01"}])
    with pytest.raises(ValueError, match="rattachement"):
        comparer_actes([{**a, "arrete": {"date": "2022-08-01", "journal_officiel": "2022-08-09"}}])
