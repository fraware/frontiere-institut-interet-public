"""Concordance des sources et de la publication destinée aux lecteurs."""
import json

import pytest

from scripts.publier_chronologies import CHRONOLOGIES, PASSAGES, SORTIE, construire, publication


def test_publication_a_jour():
    assert publication() == SORTIE.read_text(encoding="utf-8")


@pytest.fixture
def corpus():
    return [json.loads(p.read_text(encoding="utf-8")) for p in (CHRONOLOGIES, PASSAGES)]


def test_rattachement_par_identifiant(corpus):
    serie, registre = corpus
    registre["entrees"].reverse()
    assert construire(serie, registre) == publication()


@pytest.mark.parametrize("anomalie", ["doublon", "orpheline", "absence", "statut"])
def test_refus_des_incoherences(corpus, anomalie):
    serie, registre = corpus
    fiches = registre["entrees"]
    if anomalie == "doublon":
        fiches.append(fiches[0])
    elif anomalie == "orpheline":
        serie["chronologies"][0]["evenements"].pop()
    elif anomalie == "absence":
        fiches.pop()
    else:
        fiches[0]["verification_independante"] = True
    with pytest.raises(ValueError):
        construire(serie, registre)


def test_lecture_critique(corpus):
    from collections import Counter
    from scripts.publier_chronologies import LECTURE

    notes = json.loads(LECTURE.read_text(encoding="utf-8"))
    assert Counter(n["lecture"] for n in notes.values()) == {
        "passage": 39, "extrait": 4, "mixte": 2,
    }
    texte = construire(*corpus, notes)
    assert "équivalents temps plein hors ENSG en 2023" in texte
    assert "spécialistes supplémentaires de la science des données d’ici 2024" in texte
    assert "le recrutement de profils spécialisés est toujours en cours" not in texte
    notes.pop("S016-E01")
    with pytest.raises(ValueError, match="discordantes"):
        construire(*corpus, notes)


def test_resultats_de_l_etude():
    from scripts.mesurer_chronologies import mesurer

    assert mesurer() == {
        "dossiers": 10, "evenements": 45,
        "precision": {"mois": 14, "jour": 16, "annee": 13, "intervalle": 2},
        "adresses_principales": 27, "adresses_reutilisees": 8,
        "evenements_sur_adresses_reutilisees": 26,
        "debut_audition_jours": [154, 184], "audition_rapport_jours": 89,
        "arrete_prise_de_fonctions_jours": 32, "remise_signature_jours": 12,
        "remise_publication_jours": 13,
    }
