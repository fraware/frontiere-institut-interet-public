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
