"""Construit la lecture publique des chronologies à partir des deux registres."""
import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit

RACINE = Path(__file__).resolve().parents[1]
CHRONOLOGIES = RACINE / "donnees/chronologies_v9.json"
PASSAGES = RACINE / "donnees/passages_sources_evenements_v6.json"
SORTIE = RACINE / "docs/CHRONOLOGIES.md"


def lien(source):
    """Préserve les fragments et les parenthèses des adresses officielles."""
    url = source["url"]
    adresse = urlsplit(url)
    if adresse.scheme != "https" or not adresse.hostname or any(c in url for c in "<>\r\n"):
        raise ValueError(f"Adresse de source invalide : {url}")
    return f'[{source["localisation"]}](<{url}>)'


def construire(serie, registre):
    """Exige une correspondance exacte des identifiants, indépendamment de l'ordre."""
    fiches = {f["identifiant_evenement"]: f for f in registre["entrees"]}
    if len(fiches) != len(registre["entrees"]):
        raise ValueError("Identifiant de passage en double")
    if registre["relecture_humaine_independante_effectuee"] is not False:
        raise ValueError("Réviser le statut de lecture avant publication")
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
            lignes.extend([f'### {cle} · {fait["date"]} ({precision})', "",
                           fait["evenement"], ""])
            for source in (fiche["source_principale"], fiche["source_complementaire"]):
                if source is not None:
                    lignes.append(f'- {lien(source)}. {source["point_precis_etaye"]}')
            lignes.extend(["", f'**Limite.** {fiche["limites"]}', ""])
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
