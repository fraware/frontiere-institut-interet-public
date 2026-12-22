"""Restituer les fiches publiques avec leurs corrections et les accès complémentaires."""
import json
from urllib.parse import urlsplit

from scripts import publier_chronologies as publication


def preuves():
    serie, registre, lecture = (
        json.loads(p.read_text(encoding="utf-8"))
        for p in (publication.CHRONOLOGIES, publication.PASSAGES, publication.LECTURE)
    )
    # Le guide et l'atlas doivent refléter la même lecture, y compris les errata.
    if publication.construire(serie, registre, lecture) != publication.SORTIE.read_text(encoding="utf-8"):
        raise ValueError("Édition des chronologies discordante")
    fiches = {x["identifiant_evenement"]: x for x in registre["entrees"]}
    controles = json.loads((publication.RACINE / "atlas/controles.json").read_text(encoding="utf-8"))
    acces = json.loads((publication.RACINE / "atlas/acces_2026-12-22.json").read_text(encoding="utf-8"))
    resultat = []
    for dossier in serie["chronologies"]:
        for ev in dossier["evenements"]:
            cle = ev["id_evenement"]
            fiche, note = fiches[cle], lecture[cle]
            correction = note.get("rectification", {})
            pieces = correction.get("sources", [fiche["source_principale"], fiche["source_complementaire"]])
            pieces = [s for s in pieces if s]
            if "adresse" in note:
                pieces.append({"url": note["adresse"], "localisation": "Autre accès à la source ou au complément"})
            controle = controles.pop(cle, None)
            for piece in pieces + ([controle] if controle and "url" in controle else []):
                lien = urlsplit(piece["url"])
                if lien.scheme != "https" or not lien.hostname or lien.username or lien.password:
                    raise ValueError(f"Adresse non recevable pour {cle}")
            pieces = [dict(p, acces=acces[p["url"]]) for p in pieces]
            resultat.append(dict(id=cle, dossier=dossier["id_signal"], titre=dossier["titre"],
                                 date=ev["date"], precision=ev["precision"], mode=note["lecture"],
                                 fait=correction.get("evenement", ev["evenement"]),
                                 controle=controle, limite=correction.get("limites", fiche["limites"]),
                                 observation=note["observation"], rectifie=bool(correction), pieces=pieces))
    if set(acces) != {p["url"] for r in resultat for p in r["pieces"]}:
        raise ValueError("Périmètre du relevé d’accès incorrect")
    if controles:
        raise ValueError("Contrôle sans événement")
    return resultat
