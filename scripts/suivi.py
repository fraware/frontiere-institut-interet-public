"""Suivi rétrospectif. La première édition et ses hypothèses restent figées."""
import calendar
import csv
import json
import re
from collections import Counter
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

from scripts.lecture import incorporer_style
from scripts.panel import PANEL, COUPE, panel, periode

BASE = PANEL.parent / "suivi"
MOIS = (3, 6, 12, 24)
# Épisodes supplémentaires datés dans le texte des observations, sans recoder le panel.
EXTRA = {"BOR": "2023-01-01", "SOC": "2023-09-01", "FAC": "2011-10-01",
         "TEL": "2010-01-01", "RAD": "2019-02"}


def lire(nom):
    with (BASE / (nom + ".csv")).open(encoding="utf-8", newline="") as f:
        lignes = list(csv.DictReader(f, delimiter=";"))
    if any(None in r or None in r.values() for r in lignes):
        raise ValueError(nom)
    return lignes


def decaler(jour, mois):
    an, m = divmod(jour.month - 1 + mois, 12)
    an += jour.year
    return date(an, m + 1, min(jour.day, calendar.monthrange(an, m + 1)[1]))


def pertes(resultats):
    """Un résultat par item réussi à la référence. None indique une issue inconnue."""
    if not resultats:
        return None
    if any(x is not None and type(x) is not bool for x in resultats):
        raise ValueError("Résultat invalide")
    n = len(resultats)
    return resultats.count(False) / n, 1 - resultats.count(True) / n


def jours():
    dates = {m: set() for m in (0, *MOIS)}
    vus = set()
    for r in lire("revisions"):
        m = int(r["mois"])
        j = date.fromisoformat(r["utc"][:10])
        fin = decaler(date(2021, 3, 5), m)
        sha = r["revision"]
        if (not fin - timedelta(days=28) <= j < fin or sha in vus
                or not re.fullmatch("[0-9a-f]{40}", sha) or r["cas"] != "TRA"):
            raise ValueError(r)
        vus.add(sha)
        dates[m].add(j)
    return [len(v) for v in dates.values()]


def contraste(eau, ville, an, champ):
    """Variation relative au témoin, en points, à effectifs communaux constants."""
    p = {(r["cas"], int(r["annee"])): r for r in eau}
    variations = []
    for cas in (ville, "TLS"):
        a, b = p[cas, an - 1], p[cas, an]
        if a["communes"] != b["communes"] or not a[champ] or not b[champ]:
            return None
        variations.append(Decimal(b[champ]) - Decimal(a[champ]))
    return float(variations[0] - variations[1])


def donnees():
    data = panel()
    ajouts = lire("complements")
    recherches = lire("recherche")
    if len(recherches) != 50 or {r["cas"] for r in recherches} != set(data["taches"]):
        raise ValueError("Couverture des recherches")
    echeances, suites = [], []
    activite = jours()
    for r in recherches:
        k = r["cas"]
        t = data["taches"][k]
        obs = t["observations"]
        t["suite"] = r
        t["plus"] = [x for x in ajouts if x["cas"] == k]
        # Exclure les rattachements internes, la rediffusion et les seules traces de code.
        anciens = {data["sources"][x]["producteur"] for o in obs
                   for x in (o["source"], o["complement"]) if x}
        t["pluralite"] = ((len(anciens) > 1 and k not in {"ESP", "ARO", "DOS"})
                          or r["lien"] == "autre" or any(x["cas"] not in {"URV", "REN"} for x in t["plus"]))
        faits = [o for o in obs if o["episodes"] and o["horloge"] == "fait"]
        for o in obs:
            if not o["episodes"]:
                continue
            apres = [v for v in obs if v["debut"] > o["fin"]]
            position = "sans date"
            if r["date"]:
                d, f = periode(r["date"])
                position = "après" if d > o["fin"] else "avant" if f < o["debut"] else "chevauchement"
            suites.append(dict(cas=k, episode=o["id"], horloge=o["horloge"],
                               date=o["date"], types=",".join(o["episodes"]),
                               faits=",".join(v["id"] for v in apres if v["horloge"] == "fait"),
                               autres=",".join(v["id"] for v in apres if v["horloge"] != "fait"),
                               recherche=position, nature=r["nature"], lien=r["lien"],
                               complement_apres=any(x["nature"] == "fait" and x["date"]
                                                    and periode(x["date"])[0] > o["fin"]
                                                    for x in t["plus"])))
        ancre = EXTRA.get(k) or max((o["date"] for o in faits), default="")
        t["ancre"] = ancre
        t["grille"] = []
        for i, m in enumerate(MOIS, 1):
            a = b = ""
            statut = "sans ancrage"
            if ancre:
                a, b = [decaler(date.fromisoformat(s), m) for s in periode(ancre)]
                statut = ("à venir" if a > COUPE else "partielle" if b > COUPE
                          else "date incertaine" if a != b else "sans épreuve")
            indicateur = ""
            if k == "TRA":
                indicateur = f"{activite[i]} jours avec révision sur 28"
            elif k in {"BOR", "MPE", "LYO"} and m in {12, 24}:
                indicateur = f"SISPEA {a.year - 1} · résultat annuel"
            ligne = dict(cas=k, ancre=ancre, mois=m, debut=str(a), fin=str(b), statut=statut,
                         indicateur_distinct=indicateur, perte_min="", perte_max="")
            echeances.append(ligne)
            t["grille"].append(ligne)
    eau = lire("eau")
    ecarts = [[v, an, contraste(eau, v, an, "micro"), contraste(eau, v, an, "chimie")]
              for v in ("BOR", "LYO") for an in (2022, 2023, 2024)]
    return dict(data, eau=eau, jours=activite, ecarts=ecarts, episodes=suites), echeances


def page(data):
    texte = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    modele = (BASE / "modele.html").read_text(encoding="utf-8")
    return incorporer_style(modele).replace("__CORPUS__", texte)


def produire():
    data, grille = donnees()
    for nom, lignes in (("echeances", grille), ("episodes", data["episodes"])):
        with (BASE / (nom + ".csv")).open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(lignes[0]), delimiter=";", lineterminator="\n")
            w.writeheader()
            w.writerows(lignes)
    cible = Path("site_frontiere/suivi.html")
    cible.parent.mkdir(exist_ok=True)
    cible.write_text(page(data), encoding="utf-8")
    print(Counter(r["statut"] for r in grille))


if __name__ == "__main__":
    produire()
