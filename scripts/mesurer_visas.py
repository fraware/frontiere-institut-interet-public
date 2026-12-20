"""Mesurer les décalages entre avis, actes et diffusion dans le corpus JORF."""
from collections import Counter
from datetime import date
from itertools import combinations
from statistics import median


def ecart(debut, fin):
    return (date.fromisoformat(fin) - date.fromisoformat(debut)).days


def medianes_possibles(couples):
    """Extrêmes sous ordre avis-acte, en laissant varier chaque date inconnue."""
    if not couples:
        return [None, None]
    bas, haut = [], []
    for c in couples:
        borne = ecart(max(c["dates"]), c["acte"]) if c["dates"] else float("inf")
        bas.append(0 if c["incertain"] else borne)
        haut.append(borne)
    maximum = median(haut)
    return [median(bas), None if maximum == float("inf") else maximum]


def resumer(couples, seuil=30, premier=False):
    """Chaque couple contient toutes ses dates candidates et une décision de lecture."""
    mesures = []
    for c in couples:
        if c["incertain"] or not c["dates"]:
            continue
        avis = (min if premier else max)(c["dates"])
        acte = ecart(avis, c["acte"])
        diffusion = ecart(avis, c["publication"])
        if acte < 0 or diffusion < acte:
            raise ValueError(f"Chronologie contradictoire pour {c['id']}")
        mesures.append((c["id"], acte, diffusion))
    n = len(couples)
    connus = len(mesures)
    avant = sum(a <= seuil for _, a, _ in mesures)
    apres = sum(p <= seuil for _, _, p in mesures)
    return {
        "couples": n, "dates_exploitables": connus,
        "mediane_avis_acte": median(a for _, a, _ in mesures) if connus else None,
        "mediane_avis_publication": median(p for _, _, p in mesures) if connus else None,
        "mediane_acte_publication": median(p-a for _, a, p in mesures) if connus else None,
        "acte_au_seuil": avant, "publication_au_seuil": apres,
        "bornes_nombre_acte": [avant, avant + n - connus],
        "bornes_nombre_publication": [apres, apres + n - connus],
        "bornes_mediane_dernier_avis": medianes_possibles(couples) if not premier else None,
        "franchissements": [i for i, a, p in mesures if a <= seuil < p],
    }


def ordre(actes):
    """Une paire d’actes est comptée une fois, quel que soit le nombre d’avis."""
    classes = Counter()
    exemples = []
    for a, b in combinations(sorted(actes, key=lambda x: (x["acte"], x["id"])), 2):
        if a["acte"] == b["acte"]:
            classes["actes_simultanes"] += 1
        elif a["publication"] == b["publication"]:
            classes["publications_simultanees_seules"] += 1
        elif a["publication"] > b["publication"]:
            classes["inversions"] += 1
            if len(exemples) < 5:
                exemples.append([a["id"], b["id"]])
        else:
            classes["ordre_conserve"] += 1
    return {"effectifs": dict(classes), "exemples": exemples}


def sensibilite(couples):
    """Retirer une semaine ou un groupe de citations à date commune à la fois."""
    semaines = sorted({date.fromisoformat(x["publication"]).isocalendar().week for x in couples})
    groupes = Counter((c["organisme"], max(c["dates"])) for c in couples
                       if not c["incertain"] and c["dates"])
    analyses = {}
    for semaine in semaines:
        analyses[f"semaine_{semaine}"] = resumer([
            c for c in couples if date.fromisoformat(c["publication"]).isocalendar().week != semaine
        ])
    for (organisme, jour), n in sorted(groupes.items()):
        if n > 1:
            analyses[f"{organisme}_{jour}"] = resumer([
                c for c in couples if c["incertain"] or not c["dates"]
                or (c["organisme"], max(c["dates"])) != (organisme, jour)
            ])
    return analyses


def charger(dossier):
    """Joindre les trois niveaux par identifiant, avec conservation des inconnues."""
    import csv
    from scripts.extraire_visas import ORGANISMES

    def lire(nom):
        with (dossier / nom).open(encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))

    numeros = lire("sommaires.csv")
    jours = {n["numero"]: n["publication"] for n in numeros}
    textes = lire("textes.csv")
    if len(jours) != len(numeros) or len({t["id"] for t in textes}) != len(textes):
        raise ValueError("Identifiant répété")
    if Counter(t["numero"] for t in textes) != {n["numero"]: int(n["taille"]) for n in numeros}:
        raise ValueError("Sommaires incomplets")
    actes = {t["id"]: {**t, "publication": jours[t["numero"]]} for t in textes
             if t["nature"] in ("ARRETE", "DECRET")}
    if any(ecart(t["acte"], t["publication"]) < 0 for t in actes.values()):
        raise ValueError("Date d’acte postérieure au numéro")
    couples = []
    vus = set()
    for c in lire("citations.csv"):
        key = c["id"], c["organisme"]
        morceaux = c["dates"].split("|")
        if (key in vus or c["organisme"] not in ORGANISMES or len(morceaux) != int(c["clauses"])
                or actes[c["id"]]["visa"] != "1"):
            raise ValueError(f"Citation incohérente {key}")
        vus.add(key)
        dates = sorted({d for m in morceaux if m != "?" for d in m.split(",")})
        if any(ecart(d, actes[c["id"]]["acte"]) < 0 for d in dates):
            raise ValueError("Avis ultérieur à l’acte")
        couples.append({**actes[c["id"]], **c, "dates": dates, "incertain": "?" in morceaux})
    return textes, actes, couples


def bornes(couples, seuil=30):
    """Bornes par couple, y compris les citations incomplètement datées.

    Le dernier avis précède ou coïncide avec l'acte. Son ancienneté est
    comprise entre zéro et celle du plus récent avis connu, si présent.
    """
    bas = haut = 0
    for c in couples:
        g = ecart(c["acte"], c["publication"])
        maximum = ecart(max(c["dates"]), c["acte"]) if c["dates"] else float("inf")
        minimum = 0 if c["incertain"] else maximum
        bas += seuil - g < minimum and maximum <= seuil
        haut += max(minimum, seuil - g + 1) <= min(seuil, maximum)
    return [bas, haut]


def bilan(dossier):
    from scripts.extraire_visas import ORGANISMES
    textes, actes, couples = charger(dossier)
    cibles = {c["id"] for c in couples}
    return {
        "natures": dict(Counter(x["nature"] for x in textes)),
        "textes": len(textes), "actes": dict(Counter(x["nature"] for x in actes.values())),
        "avec_visa": sum(x["visa"] == "1" for x in actes.values()),
        "actes_retenus": len(cibles), "clauses": sum(int(c["clauses"]) for c in couples),
        "organismes": {o: resumer([c for c in couples if c["organisme"] == o]) for o in ORGANISMES},
        "formations_has": {f: resumer([c for c in couples if c["organisme"] == "HAS" and c["formation"] == f])
                           for f in ("CT", "CNEDiMTS", "direct")},
        "ensemble": resumer(couples), "premier": resumer(couples, premier=True),
        "partiels": sum(bool(c["dates"]) and c["incertain"] for c in couples),
        "dates_multiples": sum(len(c["dates"]) > 1 and not c["incertain"] for c in couples),
        "seuils": {h: {**resumer(couples, h), "bornes_franchissements": bornes(couples, h)}
                   for h in (7, 14, 30, 60, 90, 180)},
        "ordre_actes": ordre(actes.values()), "ordre_actes_retenus": ordre([actes[k] for k in cibles]),
        "retraits": sensibilite(couples),
        "retraits_par_organisme": {
            o: sensibilite([c for c in couples if c["organisme"] == o]) for o in ORGANISMES
        },
        "suivi_explicite": resumer([c for c in couples if c["suivi"] == "1"]),
    }


if __name__ == "__main__":
    import json
    from pathlib import Path
    print(json.dumps(bilan(Path(__file__).resolve().parents[1] / "donnees/jorf"), indent=2))
