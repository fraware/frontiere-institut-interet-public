"""Concordance de la figure d'accueil et des données longitudinales."""
from scripts.accueil import ACCUEIL, actualiser, chroniques
from scripts.panel import panel


def test_figure():
    page = ACCUEIL.read_text(encoding="utf-8")
    assert actualiser(page) == page
    lignes = chroniques()
    assert len(lignes) == 50
    assert {ligne[0] for ligne in lignes} == set(panel()["taches"])
    dates = [obs for ligne in lignes for obs in ligne[3]]
    assert len(dates) == len({obs[3] for obs in dates}) == 145
    assert all("2000-01-01" <= a <= b <= "2026-12-31" for a, b, _, _ in dates)
