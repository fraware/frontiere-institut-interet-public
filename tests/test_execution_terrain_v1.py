"""Contrôles du périmètre et de la publication des questions de recherche."""
import json
from pathlib import Path


def lire(nom):
    return json.loads((Path("donnees") / nom).read_text(encoding="utf-8"))


def test_mesures_rattachees_aux_chronologies_et_aux_lacunes():
    mesures = lire("mesures_execution_v2.json")["mesures"]
    cas = lire("plafond_preuve_publique_v2.json")["cas"]
    series = lire("chronologies_v9.json")["chronologies"]
    ids = {m["id_signal"] for m in mesures}
    assert ids == {c["id_signal"] for c in cas}
    assert ids <= {c["id_signal"] for c in series}
    questions = Path("docs/PASSAGE_DONNEES_EXECUTION_V1.md").read_text(encoding="utf-8")
    for identifiant in ids:
        assert questions.count(identifiant) == 1


def test_registre_public_limite_aux_champs_de_recherche():
    registre = lire("mesures_execution_v2.json")
    assert set(registre) == {"version", "date_reference", "objet", "mesures"}
    assert "@" not in json.dumps(registre)
    for mesure in registre["mesures"]:
        assert set(mesure) <= {
            "id_signal", "institution", "question_unique", "precision_minimale",
            "champs_minimaux", "champs_utiles",
        }


def test_document_execution_distingue_absence_et_refus():
    texte = Path("docs/EXECUTION_TERRAIN_V1.md").read_text(encoding="utf-8")
    assert "@" not in texte
    assert "Critère de clôture" in texte
    assert "refus de communication" in texte
    assert "Une absence de réponse ne constitue pas un résultat empirique" in texte
