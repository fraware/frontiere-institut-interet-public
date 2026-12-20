"""Construit la lecture publique des chronologies à partir des registres et de leur lecture critique."""
import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit

RACINE = Path(__file__).resolve().parents[1]
CHRONOLOGIES = RACINE / "donnees/chronologies_v9.json"
PASSAGES = RACINE / "donnees/passages_sources_evenements_v6.json"
LECTURE = RACINE / "donnees/lecture_chronologies_2026-12-20.json"
SORTIE = RACINE / "docs/CHRONOLOGIES.md"


def lien(source):
    """Préserve les fragments et les parenthèses des adresses officielles."""
    url = source["url"]
    adresse = urlsplit(url)
    if adresse.scheme != "https" or not adresse.hostname or any(c in url for c in "<>\r\n"):
        raise ValueError(f"Adresse de source invalide : {url}")
    return f'[{source["localisation"]}](<{url}>)'


def construire(serie, registre, lecture=None):
    """Exige une correspondance exacte des identifiants, indépendamment de l'ordre."""
    fiches = {f["identifiant_evenement"]: f for f in registre["entrees"]}
    if len(fiches) != len(registre["entrees"]):
        raise ValueError("Identifiant de passage en double")
    if registre["relecture_humaine_independante_effectuee"] is not False:
        raise ValueError("Réviser le statut de lecture avant publication")
    if lecture is None:
        lecture = json.loads(LECTURE.read_text(encoding="utf-8"))
    if set(lecture) != set(fiches):
        raise ValueError("Lecture critique et fiches discordantes")
    niveaux = {"passage": "Passage consulté", "extrait": "Extrait indexé",
               "mixte": "Passage et extrait indexé"}
    lignes = [
        "# Chronologies de la mobilisation des compétences",
        "",
        f'Corpus du {serie["date_creation"]} · {len(serie["chronologies"])} dossiers · '
        f'{len(fiches)} événements · Première lecture documentaire',
        "",
        "Chaque entrée distingue le fait rapporté, le passage retenu et la limite de lecture. "
        "Plusieurs dates peuvent renvoyer au même témoignage. La relecture indépendante reste à réaliser.",
        "",
        f"[Chronologies](../donnees/{CHRONOLOGIES.name}) · [Fiches de lecture](../donnees/{PASSAGES.name}) "
        "· [Méthode](PROTOCOLE_V1.1.md) · [Rectifications](ANALYSE_DELAIS_V10.md)",
        "",
    ]
    lignes.extend([
        "La [lecture du 20 décembre 2026](../donnees/lecture_chronologies_2026-12-20.json) "
        "distingue la consultation du passage dans le document, celle d’un extrait fourni par "
        "un moteur de recherche et les cas mixtes où les pièces complémentaires relèvent des deux modes. "
        "Les rectifications remplacent le texte concerné dans cette édition. "
        "Les deux registres d’origine conservent les formulations initiales.",
        "",
        "[Analyse et calculs](DELAIS_ET_PREUVES.md)", "",
    ])
    for cas in serie["chronologies"]:
        lignes.append(f'- [{cas["titre"]}](#{cas["id_signal"].lower()})')
    lignes.append("")
    for cas in serie["chronologies"]:
        lignes.extend([f'<a id="{cas["id_signal"].lower()}"></a>', "", f'## {cas["titre"]}', ""])
        for fait in cas["evenements"]:
            cle = fait["id_evenement"]
            fiche = fiches.pop(cle, None)
            if fiche is None:
                raise ValueError(f"Événement répété ou dépourvu de fiche : {cle}")
            if fiche["verification_independante"] is not False:
                raise ValueError(f"Statut de lecture à réviser : {cle}")
            precision = "année" if fait["precision"] == "annee" else fait["precision"]
            note = lecture[cle]
            niveau = niveaux[note["lecture"]]
            version = note.get("rectification")
            sources = [fiche["source_principale"], fiche["source_complementaire"]]
            if version:
                sources = version.get("sources", sources)
                niveau += " · Rectification"
            lignes.extend([f'### {cle} · {fait["date"]} ({precision})', "",
                           (version or fait)["evenement"], ""])
            for source in sources:
                if source is not None:
                    lignes.append(f'- {lien(source)}. {source["point_precis_etaye"]}')
            if "adresse" in note:
                lignes.append("- " + lien({"url": note["adresse"],
                                           "localisation": "Autre accès à la source ou au complément"}))
            lignes.extend(["", f'**{niveau}.** {note["observation"]}', "",
                           f'**Limite.** {(version or {}).get("limites", fiche["limites"])}', ""])
    if fiches:
        raise ValueError(f"Fiches sans événement : {sorted(fiches)}")
    return "\n".join(lignes)


def publication():
    return construire(*(json.loads(p.read_text(encoding="utf-8")) for p in (CHRONOLOGIES, PASSAGES)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verifier", action="store_true", help="Comparer sans modifier le fichier")
    if parser.parse_args().verifier:
        if SORTIE.read_text(encoding="utf-8") != publication():
            raise SystemExit("Chronologies à régénérer avec python scripts/publier_chronologies.py")
    else:
        SORTIE.write_text(publication(), encoding="utf-8")
