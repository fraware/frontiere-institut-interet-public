"""Reconstituer la série élargie sans modifier les neuf cas prospectifs."""
import argparse
import calendar
import csv
from collections import Counter
from datetime import date
from itertools import combinations
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from scripts.lecture import incorporer_style
from scripts.capacites import BASE, COUPE, corpus, date_documentaire

PANEL = BASE / "panel"
EPISODES = {"arret": "Arrêt", "echec": "Échec ou incident", "retour": "Reprise en régie",
            "perte": "Perte de savoir", "transfert": "Transfert ou substitution"}
INDICES = {"transmission": "Transmission", "documentation": "Documentation",
           "infrastructure": "Infrastructure", "personne": "Personnes clés"}
NATURES = {"pratique": "Pratique rapportée", "intention": "Intention",
           "alerte": "Risque signalé", "obstacle": "Obstacle rapporté"}
COLONNES = {
    "indices": "id nature lecture",
    "sources": "id producteur titre url",
    "taches": "id unite nom limite epreuve",
    "observations": "id date horloge source complement episodes indices repere fait",
    "codage_initial": "id episodes indices",
}


def lire(base, nom):
    with (base / (nom + ".csv")).open(encoding="utf-8", newline="") as fichier:
        lecteur = csv.DictReader(fichier, delimiter=";")
        if lecteur.fieldnames != COLONNES[nom].split():
            raise ValueError(f"{nom} : structure inattendue")
        index = {}
        for ligne in lecteur:
            if None in ligne or any(v is None or v != v.strip() or
                                    (not v and k not in {"complement", "episodes", "indices"})
                                    for k, v in ligne.items()):
                raise ValueError(f"{nom} : ligne {lecteur.line_num} invalide")
            if ligne["id"] in index:
                raise ValueError(f"{nom} : doublon {ligne['id']}")
            index[ligne["id"]] = ligne
        return index


def periode(s):
    """Intervalle fermé. Une année ne crée aucune antériorité au sein de cette année."""
    date_documentaire(s)
    debut = date.fromisoformat(s + "-01" * (2 - s.count("-")))
    if len(s) == 4:
        fin = debut.replace(month=12, day=31)
    elif len(s) == 7:
        fin = debut.replace(day=calendar.monthrange(debut.year, debut.month)[1])
    else:
        fin = debut
    return debut.isoformat(), min(fin, COUPE).isoformat()


def disjoints(a, b):
    return a["fin"] < b["debut"] or b["fin"] < a["debut"]


def panel(base=PANEL):
    initial = corpus()
    taches = lire(base, "taches")
    sources = lire(base, "sources")
    nouvelles = lire(base, "observations")
    codes = lire(base, "codage_initial")
    indices = lire(base, "indices")
    anciennes = {o["id"]: o for o in initial["observations"]}
    if (taches.keys() & initial["taches"].keys() or sources.keys() & initial["sources"].keys()
            or not codes.keys() <= anciennes.keys() or nouvelles.keys() & anciennes.keys()):
        raise ValueError("Collision ou renvoi invalide vers la série initiale")
    for cle, ligne in anciennes.items():
        ligne.update(codes.get(cle, {"episodes": "", "indices": ""}))
    for cle in nouvelles:
        if cle[:3] not in taches:
            raise ValueError(f"Tâche hors extension {cle}")
    taches.update(initial["taches"])
    sources.update(initial["sources"])
    for cle, source in sources.items():
        url = urlsplit(source["url"])
        if (not re.fullmatch(r"P[0-9]{2}", cle) or url.scheme != "https" or not url.hostname
                or url.username or url.password or re.search(r"\s", source["url"])):
            raise ValueError(f"Adresse ou code invalide {cle}")
    if len({s["url"] for s in sources.values()}) != len(sources):
        raise ValueError("Une pièce apparaît deux fois")
    for cle, t in taches.items():
        t["initial"] = cle in initial["taches"]
        t["observations"] = []
    cites = set()
    for cle, o in (anciennes | nouvelles).items():
        if (not re.fullmatch("[A-Z]{3}[0-9]{2}", cle)
                or o["horloge"] not in {"fait", "jalon", "document"}
                or o["source"] == o["complement"]):
            raise ValueError(f"Observation incohérente {cle}")
        o["debut"], o["fin"] = periode(o["date"])
        for champ, vocabulaire in (("episodes", EPISODES), ("indices", INDICES)):
            valeurs = o[champ].split(",") if o[champ] else []
            if not set(valeurs) <= vocabulaire.keys() or len(set(valeurs)) != len(valeurs):
                raise ValueError(f"Codage invalide {cle}")
            o[champ] = valeurs
        if o["indices"]:
            indice = indices.pop(cle, None)
            if indice is None or indice["nature"] not in NATURES:
                raise ValueError(f"Indice non qualifié {cle}")
            o["nature"] = indice["nature"]
            o["lecture"] = indice["lecture"]
        cites.add(o["source"])
        if o["complement"]:
            cites.add(o["complement"])
        taches[cle[:3]]["observations"].append(o)
    if indices:
        raise ValueError("Indice sans observation")
    if cites != set(sources):
        raise ValueError("Source absente ou non citée")
    for cle, t in taches.items():
        obs = t["observations"]
        if not any(disjoints(a, b) for a, b in combinations(obs, 2)):
            raise ValueError(f"Deux périodes disjointes requises pour {cle}")
    return dict(taches=taches, sources=sources, episodes=EPISODES, indices=INDICES, natures=NATURES)


def couverture(data, retrait=()):
    """Exiger deux faits disjoints puis deux pièces ou producteurs différents pour ce même couple."""
    niveaux = {k: [] for k in ("toutes", "faits", "pieces", "producteurs")}
    for cle, t in sorted(data["taches"].items()):
        obs = [o for o in t["observations"]
               if not {o["source"], o["complement"]}.intersection(retrait)]
        maximum = 0
        for a, b in combinations(obs, 2):
            if not disjoints(a, b):
                continue
            niveau = 1
            if a["horloge"] == b["horloge"] == "fait":
                niveau = 2
                if a["source"] != b["source"]:
                    niveau = 3
                    if (data["sources"][a["source"]]["producteur"] !=
                            data["sources"][b["source"]]["producteur"]):
                        niveau = 4
            maximum = max(maximum, niveau)
        for k in list(niveaux)[:maximum]:
            niveaux[k].append(cle)
    return niveaux


def suites(data):
    """Un suivi exige un fait postérieur, sans présumer de sa valeur comme résultat."""
    resultats = {}
    for indice in INDICES:
        reperes = {"avec_indice": set(), "fait_date": set(), "fait_ulterieur": set(),
                   "autre_producteur": set()}
        for cle, t in data["taches"].items():
            for o in t["observations"]:
                if indice not in o["indices"]:
                    continue
                reperes["avec_indice"].add(cle)
                if o["horloge"] != "fait":
                    continue
                reperes["fait_date"].add(cle)
                for suivant in t["observations"]:
                    if suivant["horloge"] == "fait" and suivant["debut"] > o["fin"]:
                        reperes["fait_ulterieur"].add(cle)
                        if (data["sources"][o["source"]]["producteur"] !=
                                data["sources"][suivant["source"]]["producteur"]):
                            reperes["autre_producteur"].add(cle)
        resultats[indice] = {k: sorted(v) for k, v in reperes.items()}
    return resultats


def bilan(data):
    def inventaire(champ):
        return {k: sorted(c for c, t in data["taches"].items()
                          if any(k in o[champ] for o in t["observations"]))
                for k in data[champ]}

    def tailles(retrait):
        return {k: len(v) for k, v in couverture(data, retrait).items()}

    producteurs = {s["producteur"] for s in data["sources"].values()}
    return dict(sources=len(data["sources"]),
                horloges=Counter(o["horloge"] for t in data["taches"].values()
                                 for o in t["observations"]),
                couverture=couverture(data), episodes=inventaire("episodes"),
                indices=inventaire("indices"), suites=suites(data),
                retrait_piece={k: tailles([k]) for k in sorted(data["sources"])},
                retrait_producteur={p: tailles([k for k, s in data["sources"].items()
                                               if s["producteur"] == p])
                                    for p in sorted(producteurs)})


def page(data):
    modele = (PANEL / "modele.html").read_text(encoding="utf-8")
    charge = json.dumps(data | {"niveaux": couverture(data)}, ensure_ascii=False,
                        separators=(",", ":"), sort_keys=True).replace("<", r"\u003c")
    if modele.count("@@CORPUS@@") != 1:
        raise ValueError("Modèle de publication invalide")
    return incorporer_style(modele).replace("@@CORPUS@@", charge)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--html", type=Path)
    cible = parser.parse_args().html
    donnees = panel()
    if cible:
        cible.write_text(page(donnees), encoding="utf-8")
    else:
        print(json.dumps(bilan(donnees), ensure_ascii=False, indent=2))
