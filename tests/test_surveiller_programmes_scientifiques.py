"""Contrats hors réseau du suivi des pages officielles des programmes ANR."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

import pytest

from scripts.surveiller_programmes_scientifiques import (
    SurveillanceInvalide, adresse_autorisee, charger_sources, collecter,
    empreinte_document, verifier_etat, HISTORIQUE_MAX,
)
from scripts.publier_mise_a_jour_institutionnelle import (
    PublicationRefusee, identite_branche, verifier_portee,
)

MAINTENANT = datetime(2026, 10, 14, 12, tzinfo=timezone.utc)
RACINE = Path(__file__).resolve().parents[1]
TEXTE = b"<html><body><main>" + b"Un communique institutionnel officiel sur la recherche et les projets selectionnes. " * 4 + b"</main></body></html>"
PDF = b"%PDF-1.7\ncontenu fictif d'un document de selection"


def source(identifiant="anr_essai", fmt="html"):
    return {
        "id": identifiant, "programme": "saps_cppe_2026",
        "nature_document": "appel" if fmt == "html" else "liste_selection",
        "format": fmt, "url": "https://anr.fr/fr/essai",
    }


def test_catalogue_reel_borne_a_six_urls_anr():
    catalogue = json.loads((RACINE / "institutionnel/programmes_scientifiques/sources_v1.json")
                           .read_text(encoding="utf-8"))
    sources = charger_sources(catalogue)
    assert len(sources) == 6
    assert len([s for s in sources if s["format"] == "pdf"]) == 2
    assert {s["programme"] for s in sources} == {
        "saps_cppe_2026", "anr_nrf_iabio_2026", "transversal"
    }
    assert all(s["url"].startswith("https://anr.fr/") for s in sources)
    observations = verifier_etat(json.loads(
        (RACINE / "institutionnel/programmes_scientifiques/etat_observations.json")
        .read_text(encoding="utf-8")
    ))
    assert set(observations) == {s["id"] for s in sources}
    for identifiant, item in observations.items():
        assert len(item["empreinte"]) == 64
        assert item["reference_execution"].endswith("/actions/runs/38629459886")
        assert item["observe_initialement_le"] == "2026-10-14T20:08:23+00:00"
        # Le registre est évolutif : les révisions officielles publiées
        # doivent être admises, tout en conservant une filiation cohérente.
        historique = item["historique"]
        assert isinstance(historique, list)
        assert len(historique) <= HISTORIQUE_MAX
        courant = None
        dates = []
        for numero, changement in enumerate(historique):
            assert set(changement) == {
                "observe_le", "empreinte_avant", "empreinte_apres"
            }
            assert len(changement["empreinte_avant"]) == 64
            assert len(changement["empreinte_apres"]) == 64
            if numero:
                assert changement["empreinte_avant"] == courant
            assert changement["empreinte_avant"] != changement["empreinte_apres"]
            courant = changement["empreinte_apres"]
            date = datetime.fromisoformat(changement["observe_le"])
            assert date.tzinfo is not None
            dates.append(date)
        assert dates == sorted(dates)
        if historique:
            assert courant == item["empreinte"]
            assert item["dernier_changement_le"] == historique[-1]["observe_le"]
            assert dates[0] >= datetime.fromisoformat(item["observe_initialement_le"])
        else:
            assert item["dernier_changement_le"] == item["observe_initialement_le"]
        assert item["source_id"] == identifiant


@pytest.mark.parametrize("url", [
    "http://anr.fr/fr/test", "https://evil.org/",
    "https://anr.fr.evil.org/", "https://user:pwd@anr.fr/x",
    "https://anr.fr:8443/x", "https://127.0.0.1/x",
])
def test_seules_origines_officielles_https_autorisees(url):
    with pytest.raises(SurveillanceInvalide):
        adresse_autorisee(url)


def test_empreinte_texte_html_ignore_balises_cosmetiques_et_scripts():
    page = TEXTE
    var = TEXTE.replace(b"<main>", b"<main><script>une valeur aleatoire</script><p>").replace(
        b"</main>", b"</p></main>"
    )
    assert empreinte_document(page, "html") == empreinte_document(var, "html")
    assert empreinte_document(PDF, "pdf") == hashlib.sha256(PDF).hexdigest()


def test_premiere_capture_ne_devient_pas_financement():
    s = source()
    suivant, bilan = collecter([s], {"version": 1, "observations": []},
                               MAINTENANT, acquerir=lambda _: (TEXTE, "text/html"))
    obs = suivant["observations"][0]
    assert obs["empreinte"] == empreinte_document(TEXTE, "html")
    assert obs["programme"] == "saps_cppe_2026"
    assert obs["historique"] == []
    assert bilan["modifications_documentaires"] == [
        {"source_id": "anr_essai", "statut": "premiere_observation"}
    ]
    assert bilan["transitions_institutionnelles_inferees"] == 0


def test_identite_repetee_ne_genere_aucune_proposition():
    s = source()
    premier, _ = collecter([s], {"version": 1, "observations": []},
                           MAINTENANT, acquerir=lambda _: (TEXTE, "text/html"))
    meme, bilan = collecter([s], premier, MAINTENANT,
                           acquerir=lambda _: (TEXTE, "text/html"))
    assert meme == premier
    assert bilan["modifications_documentaires"] == []


def test_revision_historique_et_non_inference():
    s = source()
    premier, _ = collecter([s], {"version": 1, "observations": []},
                           MAINTENANT, acquerir=lambda _: (TEXTE, "text/html"))
    modifie = TEXTE.replace(b"recherche", b"scientifiques")
    nouveau, bilan = collecter([s], premier, MAINTENANT,
                               acquerir=lambda _: (modifie, "text/html"))
    assert nouveau["observations"][0]["empreinte"] != premier["observations"][0]["empreinte"]
    assert nouveau["observations"][0]["historique"][0]["empreinte_avant"] == (
        premier["observations"][0]["empreinte"]
    )
    assert bilan["transitions_institutionnelles_inferees"] == 0
    assert bilan["modifications_documentaires"][0]["statut"] == "modification_a_requalifier"


def test_erreur_ne_remplace_jamais_ancienne_empreinte():
    s = source()
    premier, _ = collecter([s], {"version": 1, "observations": []},
                           MAINTENANT, acquerir=lambda _: (TEXTE, "text/html"))
    def refuse(_):
        raise OSError("Accès refusé")
    suivant, bilan = collecter([s], premier, MAINTENANT, acquerir=refuse)
    assert suivant == premier
    assert bilan["echecs"] == 1
    assert bilan["controles"][0]["cause"] == "OSError"


def test_adresse_de_publication_modifiee_refusee():
    s = source()
    premier, _ = collecter([s], {"version": 1, "observations": []},
                           MAINTENANT, acquerir=lambda _: (TEXTE, "text/html"))
    autre = {**s, "url": "https://anr.fr/fr/autre-page"}
    meme, bilan = collecter([autre], premier, MAINTENANT,
                           acquerir=lambda _: (TEXTE, "text/html"))
    assert meme == premier
    assert bilan["echecs"] == 1


def test_source_nouvelle_et_erreur_partielle_conservent_l_une():
    sources = [source(), source("anr_autre")]
    def acquerir(s):
        if s["id"] == "anr_autre":
            raise OSError("Service inaccessible")
        return TEXTE, "text/html"
    suivant, bilan = collecter(sources, {"version": 1, "observations": []},
                               MAINTENANT, acquerir=acquerir)
    assert len(suivant["observations"]) == 1
    assert bilan["succes"] == 1 and bilan["echecs"] == 1


def test_plafond_historique_et_verification_filiation():
    item = {
        "source_id": "anr_essai",
        "empreinte": "a" * 64,
        "historique": [{"avant": x} for x in range(HISTORIQUE_MAX + 1)],
    }
    with pytest.raises(SurveillanceInvalide, match="Historique"):
        verifier_etat({"version": 1, "observations": [item]})


def test_publication_n_autorise_que_l_etat_des_programmes():
    autorise = "institutionnel/programmes_scientifiques/etat_observations.json"
    assert verifier_portee("programmes", [autorise])["nombre_fichiers"] == 1
    assert identite_branche("programmes", "123456", "1") == (
        "automatisation/programmes-123456-1"
    )
    for p in ("institutionnel/programmes_scientifiques/sources_v1.json",
              "institutionnel/programmes_scientifiques/original.pdf",
              "institutionnel/veille/revue_signaux_2026_10_14.json"):
        with pytest.raises(PublicationRefusee, match="hors périmètre"):
            verifier_portee("programmes", [p])


def test_menu_et_pied_de_page_n_alterent_pas_le_contenu_principal():
    corps = b"Un programme de recherche publique et ses partenaires institutionnels. " * 5
    un = (
        b"<html><header>Menu actualite 1</header><main><article>" + corps +
        b"</article></main><footer>Informations du mois</footer></html>"
    )
    deux = (
        b"<html><header>Menu actualite 2</header><main><article>" + corps +
        b"</article></main><footer>Nouvelles recentes</footer></html>"
    )
    assert empreinte_document(un, "html") == empreinte_document(deux, "html")
    modifie = deux.replace(b"recherche publique", b"recherche territoriale")
    assert empreinte_document(un, "html") != empreinte_document(modifie, "html")


def test_l_historique_est_borne_apres_une_longue_suite_de_modifications():
    src = source()
    etat = {"version": 1, "observations": []}
    for i in range(HISTORIQUE_MAX + 5):
        # Modifier explicitement le contenu situé dans <main>.
        corps = TEXTE.replace(b"</main>", b"<p>" + str(i).encode() + b"</p></main>")
        etat, bilan = collecter([src], etat, MAINTENANT,
                                acquerir=lambda _, c=corps: (c, "text/html"))
    assert len(etat["observations"][0]["historique"]) == HISTORIQUE_MAX
    assert bilan["transitions_institutionnelles_inferees"] == 0


def test_chronologie_six_etapes_officielles_et_financement_inconnu():
    chrono = json.loads(
        (RACINE / "institutionnel/programmes_scientifiques/chronologie_documentaire_v1.json")
        .read_text(encoding="utf-8")
    )
    assert chrono["version"] == 1
    assert len(chrono["programmes"]) == 2
    ids = set()
    for programme in chrono["programmes"]:
        ids.add(programme["id"])
        etapes = programme["evenements"]
        assert [e["etape"] for e in etapes] == [
            "appel_ouvert", "appel_clos", "selection_annoncee"
        ]
        assert [e["date"] for e in etapes] == sorted(e["date"] for e in etapes)
        assert all(adresse_autorisee(e["url"]) for e in etapes)
        assert "convention_ou_notification" in programme["etapes_non_etablies"]
        assert "premier_usage_administratif" in programme["etapes_non_etablies"]
        assert not any(e["etape"] == "aide_attribuee_individuellement" for e in etapes)
    assert ids == {"saps_cppe_2026", "anr_nrf_iabio_2026"}
    saps = next(p for p in chrono["programmes"] if p["id"] == "saps_cppe_2026")
    assert saps["evenements"][2]["nombre_projets_retenus_annonces"] == 22
    assert len(saps["evenements"][2]["acronymes_selectionnes"]) == 22
    assert len(set(saps["evenements"][2]["acronymes_selectionnes"])) == 22
    assert len(saps["evenements"][2]["acronymes_liste_complementaire"]) == 5
    assert "DATSUM" in saps["evenements"][2]["acronymes_selectionnes"]
    assert set(saps["evenements"][2]["acronymes_selectionnes"]).isdisjoint(
        saps["evenements"][2]["acronymes_liste_complementaire"]
    )
    nrf = next(p for p in chrono["programmes"] if p["id"] == "anr_nrf_iabio_2026")
    selection = nrf["evenements"][2]
    assert selection["nombre_projets_retenus_annonces"] == 5
    assert len(selection["acronymes_selectionnes"]) == 5
    assert selection["piece_selection"].endswith(".pdf")
    assert "conditionné" in selection["precision"] or "dépendent" in selection["precision"]



def test_changement_du_pdf_lie_est_detecte_meme_a_texte_identique():
    texte = b"Description officielle du programme et de sa liste de projets." * 4
    def page(version):
        return (b"<html><main><article>" + texte +
                b'<a href="/fileadmin/selection/' + version +
                b'.pdf">Liste des projets selectionnes</a></article></main></html>')
    assert empreinte_document(page(b"v1"), "html") != (
        empreinte_document(page(b"v2"), "html")
    )


@pytest.mark.parametrize("code,entetes,essais", [
    (404, {}, 1), (403, {}, 1), (429, {}, 1), (503, {"Retry-After": "30"}, 1),
    (502, {}, 2), (503, {}, 2), (504, {}, 2),
])
def test_erreur_http_bornee_et_documentee(monkeypatch, code, entetes, essais):
    from urllib.error import HTTPError
    from scripts.surveiller_programmes_scientifiques import resume

    pauses = []
    appels = []
    monkeypatch.setattr("scripts.surveiller_programmes_scientifiques.time.sleep", pauses.append)

    def echec(s):
        appels.append(s)
        raise HTTPError(s["url"], code, "indisponible", entetes, None)

    initial = {"version": 1, "observations": []}
    suivant, bilan = collecter([source()], initial, MAINTENANT, acquerir=echec)
    assert suivant == initial
    assert len(appels) == essais
    assert pauses == [2] * (essais - 1)
    assert bilan["echecs"] == 1
    assert f"HTTP {code}" in resume(bilan)


@pytest.mark.parametrize("identique", [True, False])
def test_autre_acces_communique_limite_au_texte_historique(identique):
    from urllib.error import HTTPError

    s = source("anr_saps_resultats_2026")
    s.update(url="https://anr.fr/actus/details/news/communique-test/",
             nature_document="communique_selection")
    initial, _ = collecter([s], {"version": 1, "observations": []}, MAINTENANT,
                           acquerir=lambda _: (TEXTE, "text/html"))

    def lecture(item):
        if item["url"] == s["url"]:
            raise HTTPError(item["url"], 404, "absent", {}, None)
        return (TEXTE if identique else TEXTE.replace(b"officiel", b"modifie")), "text/html"

    courant, bilan = collecter([s], initial, MAINTENANT, acquerir=lecture)
    assert courant == initial
    assert bilan["succes"] == int(identique)
    assert bilan["controles"][0]["code_http_initial"] == 404
    assert len(bilan["controles"][0]["autres_acces"]) == (1 if identique else 3)


@pytest.mark.parametrize("date, succes", [("29/06/2026", 1), ("30/06/2026", 0)])
def test_autre_acces_date_et_provenance(date, succes):
    from urllib.error import HTTPError

    s = source("anr_saps_resultats_2026")
    s.update(url="https://anr.fr/actus/details/news/communique-test/",
             nature_document="communique_selection")
    initial, _ = collecter([s], {"version": 1, "observations": []}, MAINTENANT,
                           acquerir=lambda _: (TEXTE, "text/html"))

    def lecture(item):
        if item["url"] == s["url"]:
            raise HTTPError(item["url"], 404, "absent", {}, None)
        return (f"<article>{date} 22 lauréats pour co-construire les politiques publiques "
                "par l’expertise scientifique SAPS - CPPE 2026 coopération entre équipes "
                "de recherche et administrations</article>").encode(), "text/html"

    courant, bilan = collecter([s], initial, MAINTENANT, acquerir=lecture)
    assert bilan["succes"] == succes
    if succes:
        assert bilan["controles"][0]["etat"] == "modification_a_requalifier"
        changement = courant["observations"][0]["historique"][-1]
        assert changement["empreinte_avant"] == initial["observations"][0]["empreinte"]
        assert changement["adresse_consultee"] == bilan["controles"][0]["autres_acces"][0]["url"]
    else:
        assert courant == initial
