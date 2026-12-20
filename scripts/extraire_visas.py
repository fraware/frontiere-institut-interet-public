"""Repérer les six organismes dans les préambules et préparer la lecture des citations."""
import argparse
import csv
from collections import Counter
import json
from pathlib import Path
import re
import unicodedata


def normaliser(texte):
    chaine = unicodedata.normalize("NFKD", texte.casefold())
    chaine = "".join(x for x in chaine if not unicodedata.combining(x))
    return " ".join(re.findall(r"[a-z0-9]+", chaine))


ORGANISMES = {
    "HAS": ("haute autorite de sante", "has", "commission de la transparence", "commission nationale d evaluation des dispositifs medicaux"),
    "ANSES": ("agence nationale de securite sanitaire", "anses"),
    "CNIL": ("commission nationale de l informatique et des libertes", "cnil"),
    "CRE": ("commission de regulation de l energie", "cre"),
    "ARCEP": ("autorite de regulation des communications electroniques", "arcep"),
    "CNEN": ("conseil national d evaluation des normes", "conseil national de l evaluation des normes", "cnen"),
}


def reperer(texte):
    chaine = f" {normaliser(texte)} "
    return [k for k, alias in ORGANISMES.items() if any(f" {mot} " in chaine for mot in alias)]


def charger(archive):
    """Lire la dernière version de chaque pièce dans l’ordre des lots."""
    from xml.etree import ElementTree as ET
    from zipfile import ZipFile

    with ZipFile(archive) as z:
        lots = json.loads(z.read("inventaire.json"))
        noms = (Path(__file__).resolve().parents[1] / "donnees/jorf/lots.txt").read_text().splitlines()
        if [x["lot"] for x in lots] != noms or len(noms) != len(set(noms)):
            raise ValueError("Lots incomplets ou désordonnés")
        index = {}
        compte = Counter()
        for i, lot in enumerate(lots):
            for j, chemin in enumerate(lot["chemins"]):
                if "/conteneur/" in chemin or "/texte/version/" in chemin:
                    cle = chemin.split("/")[-1].removesuffix(".xml")
                    compte[cle] += 1
                    index[cle] = f"{i}/{j}"
        numeros = {}
        for cle, ref in index.items():
            if not cle.startswith("JORFCONT"):
                continue
            root = ET.fromstring(z.read(ref))
            jour = root.findtext(".//DATE_PUBLI")
            if "2026-11-16" <= jour <= "2026-12-13":
                numeros[cle] = {"jour": jour, "numero": root.findtext(".//NUM"),
                                "textes": [x.attrib["idtxt"] for x in root.iter("LIEN_TXT")],
                                "versions": compte[cle]}
        retenus = {x for n in numeros.values() for x in n["textes"]}
        textes = {}
        for cle, ref in index.items():
            if not cle.startswith("JORFTEXT"):
                continue
            brut = z.read(ref)
            root = ET.fromstring(brut)
            pub = root.findtext(".//DATE_PUBLI")
            if cle not in retenus and not ("2026-11-16" <= pub <= "2026-12-13"):
                continue
            v = root.find("VISAS")
            textes[cle] = {"acte": root.findtext(".//DATE_TEXTE"), "publication": pub,
                           "nature": root.findtext(".//NATURE"), "rang": root.findtext(".//NUM_SEQUENCE"),
                           "versions": compte[cle], "titre": root.findtext(".//TITREFULL"),
                           "visa": " ".join(" ".join(v.itertext()).split()) if v is not None else ""}
        variantes = {}
        for i, lot in enumerate(lots):
            for j, chemin in enumerate(lot["chemins"]):
                cle = chemin.split("/")[-1].removesuffix(".xml")
                if cle in numeros:
                    root = ET.fromstring(z.read(f"{i}/{j}"))
                    liens = [x.attrib["idtxt"] for x in root.iter("LIEN_TXT")]
                    if liens != numeros[cle]["textes"]:
                        variantes[lot["lot"], cle] = sorted(set(liens) ^ set(numeros[cle]["textes"]))
                elif cle in textes and "/texte/version/" in chemin and index[cle] != f"{i}/{j}":
                    root = ET.fromstring(z.read(f"{i}/{j}"))
                    v = root.find("VISAS")
                    precedent = (root.findtext(".//NATURE"), root.findtext(".//DATE_TEXTE"),
                                 root.findtext(".//DATE_PUBLI"),
                                 " ".join(" ".join(v.itertext()).split()) if v is not None else "")
                    if precedent != tuple(textes[cle][k] for k in ("nature", "acte", "publication", "visa")):
                        raise ValueError(f"Révision à qualifier pour {cle}")
    return numeros, textes, variantes, lots


def formation(texte):
    t = normaliser(texte)
    if "commission de la transparence" in t:
        return "CT"
    if "commission nationale d evaluation des dispositifs" in t:
        return "CNEDiMTS"
    return "direct"


def clauses(visa):
    for extrait in re.split(r";|(?=\bVu )", visa):
        if extrait.strip().startswith("Vu ") and reperer(extrait) and "avis" in normaliser(extrait).split():
            yield extrait.strip()


MOIS = ("janvier fevrier mars avril mai juin juillet aout septembre octobre novembre decembre").split()
CALENDRIER = re.compile(r"\b(\d{1,2})(?:er)? (" + "|".join(MOIS) + r") (\d{4})\b")


def dates(texte):
    from datetime import date

    t = normaliser(texte)
    # Dates coordonnées du visa du CNEN dans le texte 55111542.
    t = t.replace("2 juillet et du 23 juillet 2026", "2 juillet 2026 et du 23 juillet 2026")
    valeurs = {date(int(a), MOIS.index(m) + 1, int(j)).isoformat() for j, m, a in CALENDRIER.findall(t)}
    for j, m, a in re.findall(r"\b(\d{2})/(\d{2})/(\d{4})\b", texte):
        valeurs.add(date(int(a), int(m), int(j)).isoformat())
    return sorted(valeurs)


def ecrire(chemin, colonnes, lignes):
    with chemin.open("w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([colonnes, *lignes])


def extraire(archive, sortie):
    numeros, textes, variantes, lots = charger(archive)
    sortie.mkdir(exist_ok=True, parents=True)
    ecrire(sortie / "empreintes.csv", ("lot", "sha256", "pieces"),
           [(x["lot"], x["sha256"], len(x["chemins"])) for x in lots])
    sommaires, inventaire, fiches, vus = [], [], [], set()
    for cont, jo in sorted(numeros.items(), key=lambda x: x[1]["jour"]):
        num = jo["numero"]
        sommaires.append([num, cont, jo["jour"], len(jo["textes"]), jo["versions"]])
        for cle in jo["textes"]:
            doc = textes[cle]
            if cle in vus or doc["publication"] != jo["jour"]:
                raise ValueError(f"Sommaire discordant pour {cle}")
            vus.add(cle)
            nature, visa = doc["nature"], doc["visa"]
            inventaire.append([num, doc["rang"], cle, nature, doc["acte"], int(bool(visa)), doc["versions"]])
            if nature not in ("DECRET", "ARRETE"):
                continue
            for organisme in reperer(visa):
                retenus = [x for x in clauses(visa) if organisme in reperer(x)]
                if not retenus:
                    raise ValueError(f"Mention à examiner pour {cle}")
                observations = [dates(x) for x in retenus]
                identite = formation(" ".join(retenus))
                fiches.append([cle, organisme, identite, len(retenus),
                               "|".join(",".join(jours) or "?" for jours in observations),
                               int("ont decide de suivre" in normaliser(visa))])
    if [int(s[0]) for s in sommaires] != list(range(268, 292)):
        raise ValueError("Série de numéros inattendue")
    ecrire(sortie / "sommaires.csv", ("numero", "id", "publication", "taille", "occurrences"), sommaires)
    ecrire(sortie / "textes.csv", ("numero", "rang", "id", "nature", "acte", "visa", "occurrences"), inventaire)
    ecrire(sortie / "citations.csv", ("id", "organisme", "formation", "clauses", "dates", "suivi"), fiches)
    ecrire(sortie / "hors_sommaires.csv", ("id", "nature", "publication"),
           [[k, textes[k]["nature"], textes[k]["publication"]] for k in sorted(textes.keys()-vus)])
    ecrire(sortie / "variations.csv", ("lot", "sommaire", "difference_symetrique"),
           [[lot, jo, "|".join(ecart)] for (lot, jo), ecart in sorted(variantes.items())])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("sortie", type=Path)
    args = parser.parse_args()
    extraire(args.archive, args.sortie)
