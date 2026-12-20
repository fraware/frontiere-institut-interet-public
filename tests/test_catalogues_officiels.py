"""Intégrité du registre de catalogues officiels à examiner et à collecter."""
import json
from pathlib import Path
from urllib.parse import urlparse

REGISTRE = Path(__file__).resolve().parents[1] / "institutionnel/decouverte/catalogues_officiels_v1.json"


def test_inventaire_des_catalogues_et_statuts_distincts():
    registre = json.loads(REGISTRE.read_text(encoding="utf-8"))
    entrees = registre["catalogues"]
    assert len(entrees) >= 20
    ids = [x["id"] for x in entrees]
    assert len(set(ids)) == len(ids)
    assert all(x.get("nom") and x.get("producteur") and x.get("objet") for x in entrees)
    for fiche in entrees:
        documentation = urlparse(fiche["documentation"])
        assert documentation.scheme == "https" and documentation.hostname
        assert fiche["statut"]
        if fiche.get("point_entree"):
            url = urlparse(fiche["point_entree"])
            assert url.scheme == "https" and url.hostname


def test_sans_licence_la_republication_n_est_pas_presumee():
    entrees = json.loads(REGISTRE.read_text(encoding="utf-8"))["catalogues"]
    par_id = {x["id"]: x for x in entrees}
    assert "licence_a_verifier" in par_id["dgafp_referentiel_metiers"]["statut"]
    assert "volume" in par_id["insee_sirene"]["statut"] or "volumes" in par_id["insee_sirene"]["statut"]
    assert par_id["ted"]["point_entree"].startswith("https://api.ted.europa.eu/")


def test_sources_hal_cordis_restent_candidats_sans_ingestion():
    """Ne jamais confondre l'identification d'une API avec un collecteur opérationnel."""
    registre = json.loads(REGISTRE.read_text(encoding="utf-8"))
    fiches = {fiche["id"]: fiche for fiche in registre["catalogues"]}
    hal = fiches["hal_oai_moissonnage"]
    cordis = fiches["cordis_projets_recherche"]
    assert hal["documentation"] == "https://api.hal.science/docs/oai"
    assert hal["point_entree"] == "https://api.archives-ouvertes.fr/oai/hal/"
    assert "sans_ingestion" in hal["statut"]
    assert "reutilisation" in hal["statut"]
    assert cordis["documentation"] == "https://cordis.europa.eu/about/services"
    assert "sans_ingestion" in cordis["statut"]
    assert "clé" in cordis["remarque"]
    assert "quotas" in cordis["remarque"]


def test_repertoire_public_et_registre_concordent():
    """Chaque fiche figure une fois sous le bon usage avec son lien et son producteur."""
    registre = json.loads(REGISTRE.read_text(encoding="utf-8"))
    guide = REGISTRE.parents[2] / "docs" / "SOURCES.md"
    sections = {}
    for ligne in guide.read_text(encoding="utf-8").splitlines():
        if ligne.startswith("## "):
            titre = ligne[3:]
            assert titre not in sections
            sections[titre] = []
        elif ligne.startswith("| ["):
            sections[titre].append(ligne)
    fiches = registre["catalogues"]
    assert set(sections) == {fiche["usage"] for fiche in fiches}
    for usage, lignes in sections.items():
        attendues = [
            f'| [{f["nom"]}](<{f["documentation"]}>) | {f["producteur"]} |'
            for f in fiches if f["usage"] == usage
        ]
        assert sorted(lignes) == sorted(attendues)


def test_dates_et_statuts_des_sources_documentaires():
    from datetime import date

    registre = json.loads(REGISTRE.read_text(encoding="utf-8"))
    version = date.fromisoformat(registre["version"])
    for fiche in registre["catalogues"]:
        if fiche["statut"] != "decouverte_documentaire_uniquement":
            continue
        assert fiche["ingestion_testee"] is False
        jour = fiche["date_observation_documentaire"]
        if jour is not None:
            assert date.fromisoformat(jour).isoformat() == jour
            assert date.fromisoformat(jour) <= version
        assert isinstance(fiche["formats_documentes"], list)
        assert fiche["licence"].strip()
        assert fiche["acces"].strip()
