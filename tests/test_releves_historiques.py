"""Contrôles du répertoire des observations datées, y compris en clone superficiel."""
import json

import pytest

from scripts import verifier_releves_historiques as releves


def test_registre_et_liens():
    lignes = releves.lire_registre()
    assert len(lignes) == 14
    assert sum(ligne["fichiers_modifies"] for ligne in lignes) == 388
    assert releves.tableau(lignes) in releves.GUIDE.read_text(encoding="utf-8")


@pytest.mark.parametrize("champ,valeur", [
    ("revision", "main"), ("parent", "0" * 39), ("arbre", "--help"),
    ("date_revision", "2026-02-29"), ("fichiers_modifies", True),
])
def test_registre_invalide(tmp_path, monkeypatch, champ, valeur):
    ligne = releves.lire_registre()[0]
    fichier = tmp_path / "registre.json"
    fichier.write_text(json.dumps([{**ligne, champ: valeur}]), encoding="utf-8")
    monkeypatch.setattr(releves, "REGISTRE", fichier)
    with pytest.raises(ValueError):
        releves.lire_registre()
