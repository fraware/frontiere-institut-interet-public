"""Essais de divergence sans requête administrative."""
import hashlib
import json

import pytest

from scripts import verifier_reprise_acheteurs as reprise
from scripts import inventorier_reprise_decp as inventaire


def test_correspondance_des_preuves(monkeypatch):
    registre = json.loads(reprise.REGISTRE.read_bytes())["observations"]
    avis = [{"avis": x["avis_boamp"], "sha256_reponse_http": x["preuves"]["sha256_reponse_boamp"],
             "identite_acheteur": x["siret_acheteur_sans_schema_dans_avis"],
             "champ_identite": x["preuves"]["chemin_siret_dans_avis"]} for x in registre]
    with pytest.raises(ValueError, match="36 avis"):
        reprise.verifier(avis, registre)
    brut = json.dumps(avis, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
    monkeypatch.setattr(reprise, "EMPREINTE_FICHES", hashlib.sha256(brut).hexdigest())
    reprise.verifier(avis, registre[::-1])
    with pytest.raises(ValueError, match="périmètre"):
        reprise.verifier(avis, registre[:-1])
    registre[0]["preuves"]["sha256_reponse_boamp"] = "0"*64
    with pytest.raises(ValueError, match="divergente"):
        reprise.verifier(avis, registre)


def test_identite_catalogue(monkeypatch):
    fiche = {"id": "5cd57bf68b4c4179299eb0e9", "resources": []}
    monkeypatch.setattr(inventaire, "telecharger", lambda _: fiche)
    assert inventaire.inventorier()["catalogues"][0]["source_id"] == inventaire.SOURCE
    fiche["id"] = "autre"
    with pytest.raises(ValueError, match="Identifiant"):
        inventaire.inventorier()


def test_manifeste_et_pieces_inseparables(tmp_path, monkeypatch):
    from scripts import relire_reprise_acheteurs as lecture

    piece = tmp_path / "piece"
    piece.write_bytes(b"preuve")
    manifeste = tmp_path / "SHA256SUMS"
    manifeste.write_text(hashlib.sha256(piece.read_bytes()).hexdigest() + "  ./piece\n")
    with pytest.raises(ValueError, match="Manifeste"):
        lecture.controler(tmp_path)
    monkeypatch.setattr(lecture, "MANIFESTE", hashlib.sha256(manifeste.read_bytes()).hexdigest())
    lecture.controler(tmp_path)
    piece.write_bytes(b"autre")
    with pytest.raises(ValueError, match="Fichier"):
        lecture.controler(tmp_path)
